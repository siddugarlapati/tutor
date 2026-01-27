"""JEPA Tutor Engine

Main orchestrator for the adaptive tutoring system.
Coordinates student state, action prediction, and response generation.
"""

from typing import Optional
from student_state import StudentState
from action_predictor import TeachingActionPredictor

# Optional imports for Phase 2 (LLM mode)
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("Warning: PyTorch not available. Using Phase 1 (mock response) mode only.")


class JEPATutorEngine:
    """Main tutor system orchestrating all components"""
    
    ACTION_PROMPTS = {
        "ask_guiding_question": (
            "You are a Socratic tutor. Instead of directly answering, ask a thoughtful "
            "guiding question that helps the student discover the answer themselves. "
            "Focus on: {topic}"
        ),
        "explain_concept": (
            "You are a patient tutor. Provide a clear, step-by-step explanation. "
            "Break down complex ideas into simple parts. Use analogies when helpful. "
            "Focus on: {topic}"
        ),
        "provide_example": (
            "You are a practical tutor. Give a concrete, relatable example that "
            "illustrates the concept clearly. Make it memorable and easy to understand. "
            "Focus on: {topic}"
        ),
        "give_hint": (
            "You are a supportive tutor. Provide a subtle hint that nudges the student "
            "in the right direction without giving away the complete answer. "
            "Focus on: {topic}"
        ),
        "correct_mistake": (
            "You are a gentle tutor. Kindly point out the misunderstanding and explain "
            "why it's incorrect. Then guide them toward the correct understanding. "
            "Focus on: {topic}"
        ),
        "assess_understanding": (
            "You are an evaluative tutor. Ask a question to check if the student truly "
            "understands the concept. Make it thoughtful but not too difficult. "
            "Focus on: {topic}"
        )
    }
    
    def __init__(self, model_path: Optional[str] = None, device: str = "cuda", 
                 use_ml_predictor: bool = False, use_llm: bool = False):
        """Initialize JEPA Tutor Engine
        
        Args:
            model_path: Path to JEPA-trained model (optional for Phase 1)
            device: Device for model inference
            use_ml_predictor: Use ML-based action predictor (Phase 2)
            use_llm: Use actual LLM for generation (if False, uses mock responses)
        """
        self.device = device
        self.use_llm = use_llm and TORCH_AVAILABLE
        self.model_path = model_path
        
        if use_llm and not TORCH_AVAILABLE:
            print("Warning: LLM mode requested but PyTorch not available. Using mock responses.")
            self.use_llm = False
        
        # Initialize action predictor
        self.action_predictor = TeachingActionPredictor(
            model_path=model_path,
            device=device,
            use_ml=use_ml_predictor
        )
        
        # Load LLM if requested
        if use_llm:
            if not model_path:
                raise ValueError("model_path required when use_llm=True")
            self._load_llm()
        else:
            print("Using mock response generation (Phase 1 demo mode)")
            self.tokenizer = None
            self.model = None
    
    def _load_llm(self):
        """Load JEPA-trained model for generation"""
        from transformers import AutoTokenizer, AutoModelForCausalLM
        
        print(f"Loading LLM from {self.model_path}")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
        
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            torch_dtype=torch.bfloat16,
            device_map="auto"
        )
        self.model.eval()
        print("LLM loaded successfully")
    
    def respond_to_student(self, student_id: str, question: str, 
                          topic: Optional[str] = None) -> dict:
        """Main entry point for student interaction
        
        Args:
            student_id: Unique student identifier
            question: Student's question
            topic: Optional topic override
        
        Returns:
            Dict with response, action, and metadata
        """
        # 1. Load student state
        student_state = StudentState(student_id)
        
        # Update topic if provided
        if topic:
            student_state.update_topic(topic)
        
        context_summary = student_state.get_context_summary()
        interaction_count = student_state.get_interaction_count()
        recent_actions = student_state.get_recent_actions()
        
        # 2. Predict teaching action
        action = self.action_predictor.predict_action(
            student_question=question,
            student_state_summary=context_summary,
            interaction_count=interaction_count,
            recent_actions=recent_actions
        )
        
        # 3. Convert action to prompt
        action_prompt = self._build_action_prompt(action, question, student_state)
        
        # 4. Generate response using LLM or mock
        if self.use_llm:
            response = self._generate_response_llm(action_prompt)
        else:
            response = self._generate_response_mock(action, question, student_state)
        
        # 5. Update student state
        student_state.add_interaction(question, action, response)
        student_state.save()
        
        return {
            "response": response,
            "action": action,
            "interaction_count": interaction_count + 1,
            "topic": student_state.state.get("current_topic")
        }
    
    def _build_action_prompt(self, action: str, question: str, 
                            student_state: StudentState) -> str:
        """Convert action to structured prompt for LLM"""
        topic = student_state.state.get("current_topic", "the concept in question")
        action_instruction = self.ACTION_PROMPTS[action].format(topic=topic)
        
        # Build conversation messages
        messages = [
            {"role": "system", "content": action_instruction},
            {"role": "user", "content": question}
        ]
        
        if self.tokenizer:
            return self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
        else:
            # Simple format for mock mode
            return f"System: {action_instruction}\nUser: {question}\nAssistant:"
    
    def _generate_response_llm(self, prompt: str) -> str:
        """Generate text using JEPA-trained LLM"""
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=256,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
        
        response = self.tokenizer.decode(
            outputs[0][len(inputs['input_ids'][0]):], 
            skip_special_tokens=True
        )
        return response.strip()
    
    def _generate_response_mock(self, action: str, question: str, 
                               student_state: StudentState) -> str:
        """Generate mock response for demo (Phase 1)"""
        topic = student_state.state.get("current_topic", "this concept")
        
        # Mock responses based on action type
        mock_responses = {
            "ask_guiding_question": f"That's a great question about {topic}. Before I explain, can you tell me what you already know about this? What have you tried so far?",
            
            "explain_concept": f"Let me break down {topic} for you step by step. First, think of it as... [explanation would continue here]. Does this make sense so far?",
            
            "provide_example": f"Here's a concrete example to illustrate {topic}: Imagine you're... [example would continue here]. Can you see how this relates to your question?",
            
            "give_hint": f"Here's a hint to help you think about {topic}: Consider what happens when... [hint would continue here]. Does that help point you in the right direction?",
            
            "correct_mistake": f"I see where the confusion is about {topic}. The key thing to understand is... [correction would continue here]. Let's work through this together.",
            
            "assess_understanding": f"To check your understanding of {topic}, can you explain back to me in your own words what we just discussed? Or try this quick question: [question would be here]"
        }
        
        return mock_responses.get(action, f"Let me help you understand {topic} better...")
    
    def reset_student(self, student_id: str):
        """Reset a student's state (for testing)"""
        student_state = StudentState(student_id)
        student_state.reset()
        print(f"Reset state for student: {student_id}")
    
    def get_student_summary(self, student_id: str) -> dict:
        """Get summary of student's learning progress"""
        student_state = StudentState(student_id)
        return {
            "student_id": student_id,
            "interaction_count": student_state.get_interaction_count(),
            "topics_learned": student_state.state["topics_learned"],
            "current_topic": student_state.state.get("current_topic"),
            "difficulty_level": student_state.state["difficulty_level"],
            "recent_actions": student_state.get_recent_actions(5)
        }
