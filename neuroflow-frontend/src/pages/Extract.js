import React, { useState } from 'react';
import ApiService from '../api/api';
import Navbar from '../components/Navbar';

const Extract = ({ onLogout }) => {
    const [formData, setFormData] = useState({
        source: 'meeting',
        content: ''
    });
    const [loading, setLoading] = useState(false);
    const [results, setResults] = useState(null);
    const [error, setError] = useState('');

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!formData.content.trim()) {
            setError('Please enter some text to extract from.');
            return;
        }
        setLoading(true);
        setError('');
        setResults(null);

        try {
            const response = await ApiService.extractFromText(formData);
            setResults(response);
            if (response.summary && response.summary.tasks_saved === 0 && response.summary.decisions_saved === 0) {
                setError('No tasks or decisions found. Try a more specific text like: "John will prepare the PPT by tomorrow"');
            }
        } catch (err) {
            if (err.message && err.message.includes('Session expired')) {
                return; // API service handles redirect
            }
            setError(`Extraction failed: ${err.message || 'Server error. Make sure the backend is running.'}`);
            console.error('Extraction error:', err);
        } finally {
            setLoading(false);
        }
    };

    const exampleTexts = [
        "John will prepare the PPT by tomorrow 6 PM. After preparing the PPT, send it to Sarah. We decided to use PostgreSQL.",
        "Sarah needs to review the contract by Friday. Once the contract is reviewed, submit it to legal team. The team agreed to extend the deadline.",
        "Deploy the backend to AWS by next week. After deployment, notify the QA team. We finalized the testing approach."
    ];

    const handleExampleClick = (text) => {
        setFormData({ ...formData, content: text });
    };

    return (
        <div style={{
            minHeight: '100vh',
            background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)'
        }}>
            <Navbar onLogout={onLogout} />

            <div style={{
                maxWidth: '1200px',
                margin: '0 auto',
                padding: '2rem'
            }}>
                {/* Header */}
                <div style={{
                    marginBottom: '2rem'
                }}>
                    <h1 style={{
                        fontSize: '2.25rem',
                        fontWeight: 'bold',
                        color: '#1f2937',
                        marginBottom: '0.5rem'
                    }}>
                        Text Extraction
                    </h1>
                    <p style={{
                        color: '#6b7280',
                        fontSize: '1.125rem'
                    }}>
                        Extract tasks, decisions, and dependencies from unstructured text
                    </p>
                </div>

                {/* Extraction Form */}
                <div style={{
                    backgroundColor: 'white',
                    borderRadius: '16px',
                    boxShadow: '0 10px 15px rgba(0, 0, 0, 0.1)',
                    border: '1px solid #e5e7eb',
                    padding: '2rem',
                    marginBottom: '2rem'
                }}>
                    <form onSubmit={handleSubmit}>
                        <div style={{ marginBottom: '1.5rem' }}>
                            <label style={{
                                display: 'block',
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#374151',
                                marginBottom: '0.5rem'
                            }}>Source Type</label>
                            <select
                                name="source"
                                value={formData.source}
                                onChange={handleChange}
                                style={{
                                    width: '100%',
                                    padding: '0.75rem 1rem',
                                    fontSize: '1rem',
                                    border: '2px solid #e5e7eb',
                                    borderRadius: '8px',
                                    outline: 'none',
                                    transition: 'border-color 0.2s',
                                    boxSizing: 'border-box',
                                    backgroundColor: 'white'
                                }}
                                onFocus={(e) => e.target.style.borderColor = '#3b82f6'}
                                onBlur={(e) => e.target.style.borderColor = '#e5e7eb'}
                            >
                                <option value="meeting">Meeting</option>
                                <option value="email">Email</option>
                                <option value="transcript">Transcript</option>
                                <option value="document">Document</option>
                                <option value="chat">Chat</option>
                            </select>
                        </div>

                        <div style={{ marginBottom: '1.5rem' }}>
                            <label style={{
                                display: 'block',
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#374151',
                                marginBottom: '0.5rem'
                            }}>Content</label>
                            <textarea
                                name="content"
                                value={formData.content}
                                onChange={handleChange}
                                rows={8}
                                style={{
                                    width: '100%',
                                    padding: '0.75rem 1rem',
                                    fontSize: '1rem',
                                    border: '2px solid #e5e7eb',
                                    borderRadius: '8px',
                                    outline: 'none',
                                    transition: 'border-color 0.2s',
                                    boxSizing: 'border-box',
                                    resize: 'vertical',
                                    fontFamily: 'inherit'
                                }}
                                placeholder="Enter text to extract tasks, decisions, and dependencies..."
                                required
                                onFocus={(e) => e.target.style.borderColor = '#3b82f6'}
                                onBlur={(e) => e.target.style.borderColor = '#e5e7eb'}
                            />
                        </div>

                        {/* Example Texts */}
                        <div style={{ marginBottom: '1.5rem' }}>
                            <label style={{
                                display: 'block',
                                fontSize: '0.875rem',
                                fontWeight: '600',
                                color: '#374151',
                                marginBottom: '0.75rem'
                            }}>Example Texts (click to use):</label>
                            <div style={{
                                display: 'grid',
                                gap: '0.75rem'
                            }}>
                                {exampleTexts.map((text, index) => (
                                    <button
                                        key={index}
                                        type="button"
                                        onClick={() => handleExampleClick(text)}
                                        style={{
                                            textAlign: 'left',
                                            padding: '1rem',
                                            backgroundColor: '#f8fafc',
                                            border: '1px solid #e2e8f0',
                                            borderRadius: '8px',
                                            fontSize: '0.875rem',
                                            color: '#374151',
                                            cursor: 'pointer',
                                            transition: 'all 0.2s',
                                            lineHeight: '1.5'
                                        }}
                                        onMouseOver={(e) => {
                                            e.target.style.backgroundColor = '#f1f5f9';
                                            e.target.style.borderColor = '#cbd5e1';
                                        }}
                                        onMouseOut={(e) => {
                                            e.target.style.backgroundColor = '#f8fafc';
                                            e.target.style.borderColor = '#e2e8f0';
                                        }}
                                    >
                                        {text}
                                    </button>
                                ))}
                            </div>
                        </div>

                        {error && (
                            <div style={{
                                backgroundColor: '#fef2f2',
                                color: '#dc2626',
                                padding: '1rem',
                                borderRadius: '8px',
                                marginBottom: '1.5rem',
                                borderLeft: '4px solid #dc2626',
                                fontSize: '0.875rem'
                            }}>
                                {error}
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={loading}
                            style={{
                                width: '100%',
                                padding: '0.75rem 1.5rem',
                                fontSize: '1rem',
                                fontWeight: '600',
                                color: 'white',
                                background: loading ? '#9ca3af' : 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
                                border: 'none',
                                borderRadius: '8px',
                                cursor: loading ? 'not-allowed' : 'pointer',
                                transition: 'all 0.2s',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center'
                            }}
                            onMouseOver={(e) => {
                                if (!loading) {
                                    e.target.style.transform = 'translateY(-1px)';
                                    e.target.style.boxShadow = '0 4px 12px rgba(59, 130, 246, 0.4)';
                                }
                            }}
                            onMouseOut={(e) => {
                                e.target.style.transform = 'translateY(0)';
                                e.target.style.boxShadow = 'none';
                            }}
                        >
                            {loading && (
                                <div style={{
                                    width: '16px',
                                    height: '16px',
                                    border: '2px solid rgba(255, 255, 255, 0.3)',
                                    borderTop: '2px solid white',
                                    borderRadius: '50%',
                                    animation: 'spin 1s linear infinite',
                                    marginRight: '0.5rem'
                                }}></div>
                            )}
                            {loading ? 'Extracting... (AI is analyzing your text)' : 'Extract Tasks & Decisions'}
                        </button>
                    </form>
                </div>

                {/* Results */}
                {results && (
                    <div style={{
                        backgroundColor: 'white',
                        borderRadius: '16px',
                        boxShadow: '0 10px 15px rgba(0, 0, 0, 0.1)',
                        border: '1px solid #e5e7eb',
                        overflow: 'hidden'
                    }}>
                        <div style={{
                            padding: '1.5rem',
                            borderBottom: '1px solid #e5e7eb',
                            background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)'
                        }}>
                            <h2 style={{
                                fontSize: '1.5rem',
                                fontWeight: 'bold',
                                color: '#1f2937',
                                margin: 0
                            }}>Extraction Results</h2>
                        </div>

                        <div style={{ padding: '2rem' }}>
                            <div style={{
                                display: 'grid',
                                gridTemplateColumns: 'repeat(auto-fit, minmax(350px, 1fr))',
                                gap: '2rem',
                                marginBottom: '2rem'
                            }}>
                                {/* Tasks Section */}
                                <div>
                                    <h3 style={{
                                        fontSize: '1.125rem',
                                        fontWeight: '600',
                                        color: '#1f2937',
                                        marginBottom: '1rem',
                                        display: 'flex',
                                        alignItems: 'center'
                                    }}>
                                        <svg style={{
                                            width: '20px',
                                            height: '20px',
                                            color: '#3b82f6',
                                            marginRight: '0.5rem'
                                        }} fill="currentColor" viewBox="0 0 20 20">
                                            <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd" />
                                        </svg>
                                        Tasks Extracted ({results.tasks_extracted?.length || 0})
                                    </h3>
                                    <div style={{
                                        display: 'flex',
                                        flexDirection: 'column',
                                        gap: '1rem'
                                    }}>
                                        {results.tasks_extracted?.map((task, index) => (
                                            <div key={index} style={{
                                                border: '1px solid #e5e7eb',
                                                borderRadius: '8px',
                                                padding: '1rem',
                                                backgroundColor: '#fafafa'
                                            }}>
                                                <div style={{
                                                    fontWeight: '600',
                                                    color: '#1f2937',
                                                    marginBottom: '0.5rem'
                                                }}>{task.title}</div>
                                                <div style={{
                                                    fontSize: '0.875rem',
                                                    color: '#6b7280',
                                                    marginBottom: '0.75rem'
                                                }}>
                                                    Owner: {task.owner || 'Unassigned'} |
                                                    Priority: {task.priority} |
                                                    Urgency: {task.urgency}
                                                </div>
                                                {task.deadline && (
                                                    <div style={{
                                                        fontSize: '0.75rem',
                                                        color: '#9ca3af'
                                                    }}>
                                                        Deadline: {new Date(task.deadline).toLocaleString()}
                                                    </div>
                                                )}
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                {/* Decisions Section */}
                                <div>
                                    <h3 style={{
                                        fontSize: '1.125rem',
                                        fontWeight: '600',
                                        color: '#1f2937',
                                        marginBottom: '1rem',
                                        display: 'flex',
                                        alignItems: 'center'
                                    }}>
                                        <svg style={{
                                            width: '20px',
                                            height: '20px',
                                            color: '#10b981',
                                            marginRight: '0.5rem'
                                        }} fill="currentColor" viewBox="0 0 20 20">
                                            <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                                        </svg>
                                        Decisions Extracted ({results.decisions_extracted?.length || 0})
                                    </h3>
                                    <div style={{
                                        display: 'flex',
                                        flexDirection: 'column',
                                        gap: '1rem'
                                    }}>
                                        {results.decisions_extracted?.map((decision, index) => (
                                            <div key={index} style={{
                                                border: '1px solid #d1fae5',
                                                borderRadius: '8px',
                                                padding: '1rem',
                                                backgroundColor: '#f0fdf4'
                                            }}>
                                                <div style={{
                                                    color: '#065f46',
                                                    fontSize: '0.875rem',
                                                    lineHeight: '1.5'
                                                }}>{decision.decision_text}</div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </div>

                            {/* Dependencies Section */}
                            {results.dependencies_saved?.length > 0 && (
                                <div>
                                    <h3 style={{
                                        fontSize: '1.125rem',
                                        fontWeight: '600',
                                        color: '#1f2937',
                                        marginBottom: '1rem',
                                        display: 'flex',
                                        alignItems: 'center'
                                    }}>
                                        <svg style={{
                                            width: '20px',
                                            height: '20px',
                                            color: '#f59e0b',
                                            marginRight: '0.5rem'
                                        }} fill="currentColor" viewBox="0 0 20 20">
                                            <path fillRule="evenodd" d="M12.395 2.553a1 1 0 00-1.45-.385c-.345.23-.614.558-.822.88-.214.33-.403.713-.57 1.116-.334.804-.614 1.768-.84 2.734a31.365 31.365 0 00-.613 3.58 2.64 2.64 0 01-.945-1.067c-.328-.68-.398-1.534-.398-2.654A1 1 0 005.05 6.05 6.981 6.981 0 003 11a7 7 0 1011.95-4.95c-.592-.591-.98-.985-1.348-1.467-.363-.476-.724-1.063-1.207-2.03zM12.12 15.12A3 3 0 017 13s.879.5 2.5.5c0-1 .5-4 1.25-4.5.5 1 .786 1.293 1.371 1.879A2.99 2.99 0 0113 13a2.99 2.99 0 01-.879 2.121z" clipRule="evenodd" />
                                        </svg>
                                        Dependencies ({results.dependencies_saved.length})
                                    </h3>
                                    <div style={{
                                        display: 'flex',
                                        flexDirection: 'column',
                                        gap: '0.75rem'
                                    }}>
                                        {results.dependencies_saved.map((dep, index) => (
                                            <div key={index} style={{
                                                backgroundColor: '#fef3c7',
                                                border: '1px solid #fbbf24',
                                                borderRadius: '8px',
                                                padding: '1rem'
                                            }}>
                                                <div style={{
                                                    color: '#92400e',
                                                    fontSize: '0.875rem',
                                                    fontWeight: '500'
                                                }}>
                                                    "{dep.task}" depends on "{dep.depends_on}"
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>

            <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
        </div>
    );
};

export default Extract;
