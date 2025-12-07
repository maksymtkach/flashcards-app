/**
 * Test Create/Edit Page
 * Create or edit tests with drag-and-drop question ordering
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import PageLayout from '../components/PageLayout';
import testService from '../services/testService';
import './TestCreate.css';

function TestCreate() {
  const { testId } = useParams();
  const navigate = useNavigate();
  const isEditMode = !!testId;

  const [testData, setTestData] = useState({
    title: '',
    description: '',
    time_limit: '',
    access_type: 'private',
    is_public: false
  });

  const [questions, setQuestions] = useState([]);
  const [tempQuestions, setTempQuestions] = useState([]); // For questions added before test is created
  const [showQuestionForm, setShowQuestionForm] = useState(false);
  const [editingQuestion, setEditingQuestion] = useState(null);
  const [editingIndex, setEditingIndex] = useState(null); // For editing temp questions
  const [questionForm, setQuestionForm] = useState({
    question_text: '',
    points: 1,
    shuffle_answers: false,
    allow_multiple_answers: false,
    answers: [
      { answer_text: '', is_correct: false, position: 0 },
      { answer_text: '', is_correct: false, position: 1 }
    ]
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');
  const [draggedIndex, setDraggedIndex] = useState(null);

  useEffect(() => {
    if (isEditMode) {
      loadTest();
    }
  }, [testId]);

  const loadTest = async () => {
    try {
      setLoading(true);
      const data = await testService.getTestById(testId);
      setTestData({
        title: data.title,
        description: data.description || '',
        time_limit: data.time_limit || '',
        access_type: data.access_type,
        is_public: data.is_public
      });
      setQuestions(data.questions || []);
    } catch (err) {
      setError('Failed to load test');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleTestSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      // Prepare data - convert empty time_limit to null
      const submitData = {
        ...testData,
        time_limit: testData.time_limit === '' ? null : parseInt(testData.time_limit) || null
      };

      if (isEditMode) {
        await testService.updateTest(testId, submitData);
        setSuccessMessage('Test updated successfully!');
        setTimeout(() => setSuccessMessage(''), 3000);
      } else {
        // Create the test first
        const newTest = await testService.createTest(submitData);

        // Then create all temp questions
        if (tempQuestions.length > 0) {
          for (let i = 0; i < tempQuestions.length; i++) {
            const question = tempQuestions[i];
            try {
              await testService.addQuestion(newTest.id, {
                ...question,
                position: i
              });
            } catch (qErr) {
              console.error(`Failed to create question ${i + 1}:`, qErr);
            }
          }
        }

        setSuccessMessage('Test created successfully!');
        navigate(`/tests/${newTest.id}/edit`);
        return;
      }
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to save test');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleQuestionSubmit = async (e) => {
    e.preventDefault();

    // Validation
    if (!questionForm.question_text.trim()) {
      setError('Question text is required');
      return;
    }

    const validAnswers = questionForm.answers.filter(a => a.answer_text.trim());
    if (validAnswers.length < 2) {
      setError('At least 2 answers are required');
      return;
    }

    if (!validAnswers.some(a => a.is_correct)) {
      setError('At least one answer must be marked as correct');
      return;
    }

    setError('');

    const questionData = {
      ...questionForm,
      answers: validAnswers
    };

    if (isEditMode) {
      // Test exists - save to backend
      setLoading(true);
      try {
        if (editingQuestion) {
          await testService.updateQuestion(editingQuestion.id, questionData);
          setSuccessMessage('Question updated successfully!');
          loadTest();
        } else {
          await testService.addQuestion(testId, questionData);
          setSuccessMessage('Question added successfully!');
          loadTest();
        }
        setTimeout(() => setSuccessMessage(''), 3000);
      } catch (err) {
        setError(err.response?.data?.error || 'Failed to save question');
        console.error(err);
      } finally {
        setLoading(false);
      }
    } else {
      // Test doesn't exist yet - save to temp state
      if (editingIndex !== null) {
        // Update existing temp question
        const newTempQuestions = [...tempQuestions];
        newTempQuestions[editingIndex] = questionData;
        setTempQuestions(newTempQuestions);
        setSuccessMessage('Question updated!');
      } else {
        // Add new temp question
        setTempQuestions([...tempQuestions, questionData]);
        setSuccessMessage('Question added!');
      }
      setTimeout(() => setSuccessMessage(''), 3000);
    }

    resetQuestionForm();
    setShowQuestionForm(false);
  };

  const resetQuestionForm = () => {
    setQuestionForm({
      question_text: '',
      points: 1,
      shuffle_answers: false,
      allow_multiple_answers: false,
      answers: [
        { answer_text: '', is_correct: false, position: 0 },
        { answer_text: '', is_correct: false, position: 1 }
      ]
    });
    setEditingQuestion(null);
    setEditingIndex(null);
  };

  const handleEditQuestion = (question) => {
    setEditingQuestion(question);
    setQuestionForm({
      question_text: question.question_text,
      points: question.points,
      shuffle_answers: question.shuffle_answers,
      allow_multiple_answers: question.allow_multiple_answers,
      answers: question.answers.map((a, idx) => ({
        answer_text: a.answer_text,
        is_correct: a.is_correct,
        position: idx
      }))
    });
    setShowQuestionForm(true);
  };

  const handleEditTempQuestion = (index) => {
    const question = tempQuestions[index];
    setEditingIndex(index);
    setQuestionForm({
      question_text: question.question_text,
      points: question.points,
      shuffle_answers: question.shuffle_answers,
      allow_multiple_answers: question.allow_multiple_answers,
      answers: question.answers.map((a, idx) => ({
        answer_text: a.answer_text,
        is_correct: a.is_correct,
        position: idx
      }))
    });
    setShowQuestionForm(true);
  };

  const handleDeleteTempQuestion = (index) => {
    if (!window.confirm('Are you sure you want to delete this question?')) {
      return;
    }
    const newTempQuestions = tempQuestions.filter((_, idx) => idx !== index);
    setTempQuestions(newTempQuestions);
    setSuccessMessage('Question deleted!');
    setTimeout(() => setSuccessMessage(''), 3000);
  };

  const handleDeleteQuestion = async (questionId) => {
    if (!window.confirm('Are you sure you want to delete this question?')) {
      return;
    }

    try {
      await testService.deleteQuestion(questionId);
      setSuccessMessage('Question deleted successfully!');
      setTimeout(() => setSuccessMessage(''), 3000);
      loadTest();
    } catch (err) {
      setError('Failed to delete question');
      console.error(err);
    }
  };

  const addAnswer = () => {
    setQuestionForm({
      ...questionForm,
      answers: [
        ...questionForm.answers,
        { answer_text: '', is_correct: false, position: questionForm.answers.length }
      ]
    });
  };

  const removeAnswer = (index) => {
    if (questionForm.answers.length <= 2) {
      setError('At least 2 answers are required');
      return;
    }
    const newAnswers = questionForm.answers.filter((_, idx) => idx !== index);
    setQuestionForm({ ...questionForm, answers: newAnswers });
  };

  const updateAnswer = (index, field, value) => {
    const newAnswers = [...questionForm.answers];
    newAnswers[index] = { ...newAnswers[index], [field]: value };
    setQuestionForm({ ...questionForm, answers: newAnswers });
  };

  // Drag and drop handlers
  const handleDragStart = (e, index) => {
    setDraggedIndex(index);
    e.dataTransfer.effectAllowed = 'move';
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
  };

  const handleDrop = async (e, dropIndex) => {
    e.preventDefault();

    if (draggedIndex === null || draggedIndex === dropIndex) {
      setDraggedIndex(null);
      return;
    }

    const newQuestions = [...questions];
    const [draggedQuestion] = newQuestions.splice(draggedIndex, 1);
    newQuestions.splice(dropIndex, 0, draggedQuestion);

    setQuestions(newQuestions);
    setDraggedIndex(null);

    // Save new order to backend
    try {
      const questionIds = newQuestions.map(q => q.id);
      await testService.reorderQuestions(testId, questionIds);
    } catch (err) {
      console.error('Failed to reorder questions:', err);
      loadTest(); // Reload on error
    }
  };

  if (loading && !testId) {
    return (
      <PageLayout title={isEditMode ? 'Edit Test' : 'Create Test'}>
        <div className="loading">Loading...</div>
      </PageLayout>
    );
  }

  return (
    <PageLayout title={isEditMode ? 'Edit Test' : 'Create Test'}>
      <div className="test-create-container">
        {error && <div className="error-message">{error}</div>}
        {successMessage && <div className="success-message">{successMessage}</div>}

        {!isEditMode && (
          <div className="info-message">
            <p>Fill in the test information and add questions below. Click "Save Test" when you're done.</p>
          </div>
        )}

        {/* Test Info Form */}
        <div className="test-form-section">
          <h2>Test Information</h2>
          <form onSubmit={handleTestSubmit} className="test-form">
            <div className="form-group">
              <label>Title</label>
              <input
                type="text"
                value={testData.title}
                onChange={(e) => setTestData({ ...testData, title: e.target.value })}
                placeholder="Test title"
                required
              />
            </div>

            <div className="form-group">
              <label>Description</label>
              <textarea
                value={testData.description}
                onChange={(e) => setTestData({ ...testData, description: e.target.value })}
                placeholder="Test description (optional)"
                rows={3}
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>Time Limit (minutes)</label>
                <input
                  type="number"
                  value={testData.time_limit}
                  onChange={(e) => setTestData({ ...testData, time_limit: e.target.value })}
                  placeholder="Optional"
                  min="1"
                />
              </div>

              <div className="form-group">
                <label>Access Type</label>
                <select
                  value={testData.access_type}
                  onChange={(e) => setTestData({ ...testData, access_type: e.target.value })}
                >
                  <option value="private">Private</option>
                  <option value="public">Public</option>
                  <option value="assessment">Assessment for Students</option>
                </select>
              </div>
            </div>

            <button type="submit" className="btn-submit" disabled={loading}>
              {loading ? 'Saving...' : (isEditMode ? 'Update Test Info' : 'Save Test')}
            </button>
          </form>
        </div>

        {/* Questions Section */}
        <div className="questions-section">
          <div className="questions-header">
            <h2>Questions ({isEditMode ? questions.length : tempQuestions.length})</h2>
              <button
                onClick={() => {
                  resetQuestionForm();
                  setShowQuestionForm(!showQuestionForm);
                }}
                className="btn-add-question"
              >
                {showQuestionForm ? 'Cancel' : 'Add Question'}
              </button>
            </div>

            {/* Question Form */}
            {showQuestionForm && (
              <div className="question-form-container">
                <h3>{(editingQuestion || editingIndex !== null) ? 'Edit Question' : 'New Question'}</h3>
                <form onSubmit={handleQuestionSubmit} className="question-form">
                  <div className="form-group">
                    <label>Question Text</label>
                    <textarea
                      value={questionForm.question_text}
                      onChange={(e) => setQuestionForm({ ...questionForm, question_text: e.target.value })}
                      placeholder="Enter your question"
                      rows={3}
                      required
                    />
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Points</label>
                      <input
                        type="number"
                        value={questionForm.points}
                        onChange={(e) => setQuestionForm({ ...questionForm, points: parseInt(e.target.value) })}
                        min="1"
                        required
                      />
                    </div>

                    <div className="form-group checkbox-group">
                      <label>
                        <input
                          type="checkbox"
                          checked={questionForm.shuffle_answers}
                          onChange={(e) => setQuestionForm({ ...questionForm, shuffle_answers: e.target.checked })}
                        />
                        Shuffle Answers
                      </label>
                    </div>

                    <div className="form-group checkbox-group">
                      <label>
                        <input
                          type="checkbox"
                          checked={questionForm.allow_multiple_answers}
                          onChange={(e) => setQuestionForm({ ...questionForm, allow_multiple_answers: e.target.checked })}
                        />
                        Multiple Correct Answers
                      </label>
                    </div>
                  </div>

                  <div className="answers-section">
                    <label>Answers</label>
                    {questionForm.answers.map((answer, idx) => (
                      <div key={idx} className="answer-row">
                        <input
                          type="checkbox"
                          checked={answer.is_correct}
                          onChange={(e) => updateAnswer(idx, 'is_correct', e.target.checked)}
                          title="Mark as correct"
                        />
                        <input
                          type="text"
                          value={answer.answer_text}
                          onChange={(e) => updateAnswer(idx, 'answer_text', e.target.value)}
                          placeholder={`Answer ${idx + 1}`}
                          required
                        />
                        {questionForm.answers.length > 2 && (
                          <button
                            type="button"
                            onClick={() => removeAnswer(idx)}
                            className="btn-remove-answer"
                          >
                            ×
                          </button>
                        )}
                      </div>
                    ))}
                    <button type="button" onClick={addAnswer} className="btn-add-answer">
                      + Add Answer
                    </button>
                  </div>

                  <div className="form-actions">
                    <button type="submit" className="btn-submit" disabled={loading}>
                      {loading ? 'Saving...' : ((editingQuestion || editingIndex !== null) ? 'Update Question' : 'Add Question')}
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setShowQuestionForm(false);
                        resetQuestionForm();
                      }}
                      className="btn-cancel"
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              </div>
            )}

            {/* Questions List */}
            <div className="questions-list">
              {(isEditMode ? questions : tempQuestions).length === 0 ? (
                <div className="empty-state">
                  <p>No questions yet. Click "Add Question" to get started!</p>
                </div>
              ) : (
                <>
                  {/* In Edit Mode - show saved questions with drag-and-drop */}
                  {isEditMode && questions.map((question, index) => (
                    <div
                      key={question.id}
                      className="question-item"
                      draggable
                      onDragStart={(e) => handleDragStart(e, index)}
                      onDragOver={handleDragOver}
                      onDrop={(e) => handleDrop(e, index)}
                    >
                      <div className="question-drag-handle">⋮⋮</div>
                      <div className="question-content">
                        <div className="question-header">
                          <span className="question-number">Q{index + 1}</span>
                          <span className="question-points">{question.points} pts</span>
                        </div>
                        <p className="question-text">{question.question_text}</p>
                        <div className="question-options">
                          {question.shuffle_answers && <span className="option-badge">SHUFFLE</span>}
                          {question.allow_multiple_answers && <span className="option-badge">MULTIPLE</span>}
                        </div>
                        <div className="question-answers">
                          {question.answers.map((answer, idx) => (
                            <div key={idx} className={`answer-display ${answer.is_correct ? 'correct' : ''}`}>
                              {answer.is_correct && '✓ '}
                              {answer.answer_text}
                            </div>
                          ))}
                        </div>
                      </div>
                      <div className="question-actions">
                        <button onClick={() => handleEditQuestion(question)} className="btn-edit">
                          Edit
                        </button>
                        <button onClick={() => handleDeleteQuestion(question.id)} className="btn-delete">
                          Delete
                        </button>
                      </div>
                    </div>
                  ))}

                  {/* In Create Mode - show temp questions without drag-and-drop */}
                  {!isEditMode && tempQuestions.map((question, index) => (
                    <div key={index} className="question-item">
                      <div className="question-content">
                        <div className="question-header">
                          <span className="question-number">Q{index + 1}</span>
                          <span className="question-points">{question.points} pts</span>
                        </div>
                        <p className="question-text">{question.question_text}</p>
                        <div className="question-options">
                          {question.shuffle_answers && <span className="option-badge">SHUFFLE</span>}
                          {question.allow_multiple_answers && <span className="option-badge">MULTIPLE</span>}
                        </div>
                        <div className="question-answers">
                          {question.answers.map((answer, idx) => (
                            <div key={idx} className={`answer-display ${answer.is_correct ? 'correct' : ''}`}>
                              {answer.is_correct && '✓ '}
                              {answer.answer_text}
                            </div>
                          ))}
                        </div>
                      </div>
                      <div className="question-actions">
                        <button onClick={() => handleEditTempQuestion(index)} className="btn-edit">
                          Edit
                        </button>
                        <button onClick={() => handleDeleteTempQuestion(index)} className="btn-delete">
                          Delete
                        </button>
                      </div>
                    </div>
                  ))}
                </>
              )}
            </div>
          </div>

        <div className="form-footer">
          <button onClick={() => navigate('/tests')} className="btn-back">
            ← Back to Tests
          </button>
        </div>
      </div>
    </PageLayout>
  );
}

export default TestCreate;
