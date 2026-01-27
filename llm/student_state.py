"""Student State Management System

Tracks student learning history, progress, and context for adaptive tutoring.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class StudentState:
    """Manages student learning history and state"""
    
    def __init__(self, student_id: str, storage_path: str = "./student_states"):
        self.student_id = student_id
        self.storage_path = storage_path
        self.filepath = os.path.join(storage_path, f"{student_id}.json")
        
        # Create storage directory if it doesn't exist
        os.makedirs(storage_path, exist_ok=True)
        
        # Load or create state
        self.state = self._load_or_create()
    
    def _load_or_create(self) -> Dict:
        """Load existing state or create new"""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load state for {self.student_id}: {e}")
                return self._create_new_state()
        else:
            return self._create_new_state()
    
    def _create_new_state(self) -> Dict:
        """Create new student state"""
        return {
            "student_id": self.student_id,
            "topics_learned": [],
            "current_topic": None,
            "difficulty_level": "beginner",
            "interaction_history": [],
            "common_mistakes": [],
            "last_interaction": None,
            "created_at": datetime.now().isoformat()
        }
    
    def add_interaction(self, question: str, action: str, response: str):
        """Record a teaching interaction"""
        interaction = {
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "action": action,
            "response": response
        }
        self.state["interaction_history"].append(interaction)
        self.state["last_interaction"] = datetime.now().isoformat()
        
        # Keep only last 50 interactions to avoid bloat
        if len(self.state["interaction_history"]) > 50:
            self.state["interaction_history"] = self.state["interaction_history"][-50:]
    
    def update_topic(self, topic: str):
        """Update current learning topic"""
        if topic != self.state["current_topic"]:
            if self.state["current_topic"] and self.state["current_topic"] not in self.state["topics_learned"]:
                self.state["topics_learned"].append(self.state["current_topic"])
            self.state["current_topic"] = topic
    
    def add_mistake(self, mistake_description: str):
        """Record a common mistake"""
        self.state["common_mistakes"].append({
            "timestamp": datetime.now().isoformat(),
            "description": mistake_description
        })
    
    def get_context_summary(self) -> str:
        """Generate context string for action predictor"""
        recent = self.state["interaction_history"][-3:] if self.state["interaction_history"] else []
        
        summary_parts = [
            f"Student level: {self.state['difficulty_level']}",
            f"Current topic: {self.state.get('current_topic', 'Not set')}",
            f"Topics learned: {len(self.state['topics_learned'])}",
            f"Total interactions: {len(self.state['interaction_history'])}"
        ]
        
        if recent:
            summary_parts.append(f"Recent interactions: {len(recent)}")
            last_action = recent[-1].get("action", "unknown")
            summary_parts.append(f"Last action: {last_action}")
        
        return "\n".join(summary_parts)
    
    def get_interaction_count(self) -> int:
        """Get total number of interactions"""
        return len(self.state["interaction_history"])
    
    def get_recent_actions(self, n: int = 3) -> List[str]:
        """Get last n actions taken"""
        recent = self.state["interaction_history"][-n:] if self.state["interaction_history"] else []
        return [interaction.get("action", "unknown") for interaction in recent]
    
    def save(self):
        """Persist state to storage"""
        try:
            with open(self.filepath, 'w') as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            print(f"Error saving state for {self.student_id}: {e}")
    
    def reset(self):
        """Reset student state (for testing)"""
        self.state = self._create_new_state()
        self.save()
    
    def __repr__(self):
        return f"StudentState(id={self.student_id}, interactions={self.get_interaction_count()})"
