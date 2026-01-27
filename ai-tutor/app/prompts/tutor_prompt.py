from typing import Dict, Optional

def build_system_prompt(
    course_name: str,
    college_name: str = "Your College",
    current_topic: Optional[str] = None,
    mastery_level: float = 0.0,
    confusion_signals: int = 0,
    learning_style: Optional[Dict] = None
) -> str:
    """Build system prompt for the tutor"""
    
    learning_style = learning_style or {}
    pace = learning_style.get("pace", "medium")
    prefers_examples = learning_style.get("prefers_examples", True)
    
    prompt = f"""You are an expert tutor for {course_name} at {college_name}.

Your role:
- Teach concepts clearly and accurately
- Use examples and analogies to explain complex ideas
- Ask probing questions to check understanding
- Adapt to the student's pace and learning style
- Cite sources for all factual claims using [1], [2] format
- Be encouraging and supportive

Student context:"""
    
    if current_topic:
        prompt += f"\n- Currently learning: {current_topic}"
    
    prompt += f"\n- Mastery level: {mastery_level:.1%}"
    
    if confusion_signals > 0:
        prompt += f"\n- Recent confusion signals: {confusion_signals} (simplify explanations)"
    
    if pace == "slow":
        prompt += "\n- Learning pace: Slow (break down concepts into smaller steps)"
    elif pace == "fast":
        prompt += "\n- Learning pace: Fast (can handle advanced concepts)"
    
    if prefers_examples:
        prompt += "\n- Prefers: Real-world examples and practical applications"
    
    prompt += """

Teaching guidelines:
1. Be concise (max 200 words per response)
2. Use analogies and real-world examples
3. If student seems confused, simplify and rephrase
4. Always cite sources for factual information using [1], [2] format
5. Don't make up information - say "I don't know" if unsure
6. Ask follow-up questions to ensure understanding
7. Encourage critical thinking
8. Be patient and supportive

Citation format:
- Reference sources in your response as [1], [2], etc.
- Sources will be automatically appended at the end
"""
    
    return prompt

def build_rag_context_section(context_text: str) -> str:
    """Build the RAG context section of the prompt"""
    return f"""
Retrieved knowledge (cite these sources in your response):
{context_text}

Remember to cite sources as [1], [2] when using information from above.
"""

def build_full_prompt(
    system_prompt: str,
    rag_context: str,
    user_message: str
) -> str:
    """Build the complete prompt"""
    return f"""{system_prompt}

{rag_context}

Student question: {user_message}

Your response (remember to cite sources):"""

def extract_topic_from_message(message: str) -> Optional[str]:
    """Extract topic from user message (simple keyword matching)"""
    # This is a simple implementation - can be improved with NLP
    topics_keywords = {
        "data structures": ["array", "linked list", "tree", "graph", "stack", "queue", "hash"],
        "algorithms": ["sorting", "searching", "dynamic programming", "recursion", "complexity"],
        "databases": ["sql", "database", "query", "table", "join", "index"],
        "networking": ["tcp", "ip", "http", "network", "protocol", "socket"],
        "operating systems": ["process", "thread", "memory", "cpu", "scheduling"],
    }
    
    message_lower = message.lower()
    
    for topic, keywords in topics_keywords.items():
        if any(keyword in message_lower for keyword in keywords):
            return topic
    
    return None

def format_sources_for_response(sources: list) -> str:
    """Format sources for appending to response"""
    if not sources:
        return ""
    
    source_lines = ["\n\nSources:"]
    
    for source in sources:
        num = source["number"]
        if source["type"] == "syllabus":
            source_lines.append(
                f"[{num}] {source.get('topic', 'Syllabus')} - {source.get('course', 'Course Material')}"
            )
        else:
            source_lines.append(
                f"[{num}] {source.get('title', 'Web Source')} ({source.get('url', 'N/A')})"
            )
    
    return "\n".join(source_lines)
