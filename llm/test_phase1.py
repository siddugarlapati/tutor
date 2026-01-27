"""Quick test script for Phase 1 components"""

import sys
import traceback


def test_student_state():
    """Test student state management"""
    print("Testing StudentState...")
    from student_state import StudentState
    
    # Create new student
    student = StudentState("test_student_001")
    assert student.student_id == "test_student_001"
    assert student.get_interaction_count() == 0
    
    # Add interaction
    student.add_interaction("What is recursion?", "ask_guiding_question", "Can you tell me...")
    assert student.get_interaction_count() == 1
    
    # Update topic
    student.update_topic("recursion")
    assert student.state["current_topic"] == "recursion"
    
    # Save and reload
    student.save()
    student2 = StudentState("test_student_001")
    assert student2.get_interaction_count() == 1
    assert student2.state["current_topic"] == "recursion"
    
    # Cleanup
    student.reset()
    
    print("✅ StudentState tests passed")


def test_action_predictor():
    """Test action predictor"""
    print("\nTesting TeachingActionPredictor...")
    from action_predictor import TeachingActionPredictor
    
    predictor = TeachingActionPredictor(use_ml=False)
    
    # Test confusion pattern
    action = predictor.predict_action(
        "I don't understand recursion",
        "Student level: beginner",
        interaction_count=0,
        recent_actions=[]
    )
    assert action == "ask_guiding_question"
    
    # Test example request
    action = predictor.predict_action(
        "Can you show me an example?",
        "Student level: beginner",
        interaction_count=1,
        recent_actions=["ask_guiding_question"]
    )
    assert action == "provide_example"
    
    # Test assessment trigger
    action = predictor.predict_action(
        "I think I get it now",
        "Student level: beginner",
        interaction_count=3,
        recent_actions=["ask_guiding_question", "provide_example", "explain_concept"]
    )
    assert action == "assess_understanding"
    
    print("✅ TeachingActionPredictor tests passed")


def test_tutor_engine():
    """Test tutor engine"""
    print("\nTesting JEPATutorEngine...")
    from tutor_engine import JEPATutorEngine
    
    tutor = JEPATutorEngine(use_llm=False)
    
    # Test single interaction
    result = tutor.respond_to_student(
        student_id="test_student_002",
        question="What is a variable?",
        topic="variables"
    )
    
    assert "response" in result
    assert "action" in result
    assert result["action"] in ["ask_guiding_question", "explain_concept", "provide_example", 
                                 "give_hint", "correct_mistake", "assess_understanding"]
    assert result["interaction_count"] == 1
    
    # Test multiple interactions
    for i in range(3):
        result = tutor.respond_to_student(
            student_id="test_student_002",
            question=f"Question {i+2}",
            topic="variables"
        )
    
    assert result["interaction_count"] == 4
    
    # Test student summary
    summary = tutor.get_student_summary("test_student_002")
    assert summary["interaction_count"] == 4
    assert summary["current_topic"] == "variables"
    
    # Cleanup
    tutor.reset_student("test_student_002")
    
    print("✅ JEPATutorEngine tests passed")


def test_integration():
    """Test full integration"""
    print("\nTesting Full Integration...")
    from tutor_engine import JEPATutorEngine
    
    tutor = JEPATutorEngine(use_llm=False)
    student_id = "integration_test_student"
    
    # Simulate learning session
    questions = [
        ("I don't understand loops", "loops"),
        ("Can you give me an example?", "loops"),
        ("What about nested loops?", "loops"),
        ("I think I understand now", "loops")
    ]
    
    for i, (question, topic) in enumerate(questions):
        result = tutor.respond_to_student(student_id, question, topic)
        print(f"  Q{i+1}: {question[:30]}... → Action: {result['action']}")
        assert result["interaction_count"] == i + 1
    
    # Verify state persistence
    summary = tutor.get_student_summary(student_id)
    assert summary["interaction_count"] == 4
    assert len(summary["recent_actions"]) > 0
    
    # Cleanup
    tutor.reset_student(student_id)
    
    print("✅ Integration tests passed")


def main():
    """Run all tests"""
    print("="*70)
    print("  PHASE 1 COMPONENT TESTS")
    print("="*70)
    
    tests = [
        test_student_state,
        test_action_predictor,
        test_tutor_engine,
        test_integration
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"❌ {test.__name__} FAILED:")
            print(f"   {str(e)}")
            traceback.print_exc()
    
    print("\n" + "="*70)
    print(f"  TEST RESULTS: {passed} passed, {failed} failed")
    print("="*70)
    
    if failed == 0:
        print("\n✅ All Phase 1 components working correctly!")
        print("\nNext steps:")
        print("  1. Run demo: python demo.py")
        print("  2. Create teaching dataset for Phase 2")
        print("  3. Train JEPA model on teaching data")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix before proceeding.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
