"""Teaching Action Predictor

Predicts optimal teaching action based on student context.
Phase 1: Rule-based mock implementation
Phase 2: Will use JEPA-trained embeddings + classifier
"""

from typing import Optional
import re

# Optional imports for Phase 2 (ML mode)
try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("Warning: PyTorch not available. Using Phase 1 (rule-based) mode only.")


class TeachingActionPredictor:
    """Predicts teaching action using context analysis
    
    Phase 1: Rule-based heuristics
    Phase 2: JEPA embedding + trained classifier
    """
    
    ACTIONS = [
        "ask_guiding_question",
        "explain_concept",
        "provide_example",
        "give_hint",
        "correct_mistake",
        "assess_understanding"
    ]
    
    def __init__(self, model_path: Optional[str] = None, device: str = "cuda", use_ml: bool = False):
        """Initialize action predictor
        
        Args:
            model_path: Path to JEPA-trained model (for Phase 2)
            device: Device for model inference
            use_ml: Whether to use ML-based prediction (Phase 2)
        """
        self.device = device
        self.use_ml = use_ml and TORCH_AVAILABLE
        self.model_path = model_path
        
        if use_ml and not TORCH_AVAILABLE:
            print("Warning: ML mode requested but PyTorch not available. Using rule-based mode.")
            self.use_ml = False
        
        if self.use_ml and model_path:
            self._load_ml_components()
        else:
            print("Using rule-based action prediction (Phase 1)")
    
    def _load_ml_components(self):
        """Load JEPA model and action classifier (Phase 2)"""
        from transformers import AutoTokenizer, AutoModelForCausalLM
        
        print(f"Loading JEPA model from {self.model_path}")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            torch_dtype=torch.bfloat16,
            device_map="auto"
        )
        self.model.eval()
        
        # Action classifier head (will be trained in Phase 2)
        hidden_size = self.model.config.hidden_size
        self.action_classifier = nn.Linear(hidden_size, len(self.ACTIONS)).to(self.device)
        print("ML components loaded successfully")
    
    def predict_action(self, student_question: str, student_state_summary: str, 
                      interaction_count: int = 0, recent_actions: list = None) -> str:
        """Predict best teaching action
        
        Args:
            student_question: Current student question
            student_state_summary: Summary of student state
            interaction_count: Number of previous interactions
            recent_actions: List of recent actions taken
        
        Returns:
            Teaching action string
        """
        if self.use_ml:
            return self._predict_action_ml(student_question, student_state_summary)
        else:
            return self._predict_action_rules(student_question, student_state_summary, 
                                             interaction_count, recent_actions or [])
    
    def _predict_action_rules(self, question: str, state_summary: str, 
                             interaction_count: int, recent_actions: list) -> str:
        """Rule-based action prediction (Phase 1)"""
        
        question_lower = question.lower()
        
        # Pattern 1: Student expresses confusion → Ask guiding question
        confusion_patterns = [
            "don't understand", "confused", "not sure", "what is", "what does",
            "how do", "can you explain", "i'm lost", "help me understand"
        ]
        if any(pattern in question_lower for pattern in confusion_patterns):
            # First time confused → ask guiding question
            if interaction_count == 0 or "ask_guiding_question" not in recent_actions:
                return "ask_guiding_question"
            # Already asked question → provide example
            elif "provide_example" not in recent_actions:
                return "provide_example"
            # Already gave example → explain concept
            else:
                return "explain_concept"
        
        # Pattern 2: Student asks for example
        if any(word in question_lower for word in ["example", "show me", "demonstrate"]):
            return "provide_example"
        
        # Pattern 3: Student made a mistake (contains "wrong", "error", "incorrect")
        if any(word in question_lower for word in ["wrong", "error", "incorrect", "mistake"]):
            return "correct_mistake"
        
        # Pattern 4: Student asks "why" → deeper explanation
        if "why" in question_lower:
            return "explain_concept"
        
        # Pattern 5: After 2-3 interactions → assess understanding
        if interaction_count > 0 and interaction_count % 3 == 0:
            if "assess_understanding" not in recent_actions[-2:]:
                return "assess_understanding"
        
        # Pattern 6: Student seems stuck → give hint
        if any(word in question_lower for word in ["stuck", "hint", "clue", "tip"]):
            return "give_hint"
        
        # Pattern 7: Short question or follow-up → give hint first
        if len(question.split()) < 5 and interaction_count > 0:
            return "give_hint"
        
        # Default: Explain concept for new topics
        return "explain_concept"
    
    def _predict_action_ml(self, question: str, state_summary: str) -> str:
        """ML-based action prediction using JEPA embeddings (Phase 2)"""
        # Combine question + state into context
        context = f"Student context: {state_summary}\nQuestion: {question}"
        
        # Get JEPA embedding
        embedding = self._get_context_embedding(context)
        
        # Classify action
        with torch.no_grad():
            logits = self.action_classifier(embedding.unsqueeze(0))
            action_idx = torch.argmax(logits, dim=-1).item()
        
        return self.ACTIONS[action_idx]
    
    def _get_context_embedding(self, context_text: str):
        """Extract JEPA embedding from context (Phase 2)"""
        if not TORCH_AVAILABLE:
            raise RuntimeError("PyTorch not available")
        
        inputs = self.tokenizer(context_text, return_tensors="pt", truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model(**inputs, output_hidden_states=True)
            # Use last token embedding (same as JEPA training)
            embedding = outputs.hidden_states[-1][0, -1, :]
        
        return embedding
    
    def train_classifier(self, training_data, epochs: int = 10, lr: float = 1e-4):
        """Train action classifier head (Phase 2)
        
        Args:
            training_data: List of (context, action_label) tuples
            epochs: Number of training epochs
            lr: Learning rate
        """
        if not TORCH_AVAILABLE:
            raise RuntimeError("PyTorch not available. Cannot train classifier.")
        if not self.use_ml:
            raise RuntimeError("Cannot train classifier in rule-based mode")
        
        optimizer = torch.optim.AdamW(self.action_classifier.parameters(), lr=lr)
        action_to_idx = {action: idx for idx, action in enumerate(self.ACTIONS)}
        
        print(f"Training action classifier for {epochs} epochs...")
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            total = 0
            
            for context, action_label in training_data:
                # Get embedding
                embedding = self._get_context_embedding(context)
                
                # Forward pass
                logits = self.action_classifier(embedding.unsqueeze(0))
                target = torch.tensor([action_to_idx[action_label]]).to(self.device)
                
                # Compute loss
                loss = nn.functional.cross_entropy(logits, target)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                # Track metrics
                total_loss += loss.item()
                pred = torch.argmax(logits, dim=-1)
                correct += (pred == target).sum().item()
                total += 1
            
            accuracy = correct / total
            avg_loss = total_loss / total
            print(f"Epoch {epoch+1}/{epochs} - Loss: {avg_loss:.4f}, Accuracy: {accuracy:.4f}")
        
        print("Classifier training complete!")
