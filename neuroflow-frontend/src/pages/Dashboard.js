import React, { useEffect, useState } from "react";
import ApiService from "../api/api";
import Navbar from "../components/Navbar";

export default function Dashboard({ onLogout }) {
  const [tasks, setTasks] = useState([]);
  const [decisions, setDecisions] = useState([]);
  const [dependencies, setDependencies] = useState([]);
  const [summary, setSummary] = useState({
    total_tasks: 0,
    pending_tasks: 0,
    completed_tasks: 0,
    overdue_tasks: 0,
    total_decisions: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const userName = localStorage.getItem('user_name') || 'User';

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [tasksData, decisionsData, summaryData, depsData] = await Promise.all([
        ApiService.getTasks(),
        ApiService.getDecisions(),
        ApiService.getSummary(),
        ApiService.getDependencies()
      ]);

      setTasks(tasksData);
      setDecisions(decisionsData);
      setSummary(summaryData);
      setDependencies(depsData);
    } catch (err) {
      setError('Failed to load data');
      console.error('Error fetching data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCompleteTask = async (taskId) => {
    try {
      if (!taskId) {
        console.error('Task ID is undefined or null');
        return;
      }
      await ApiService.completeTask(taskId);
      fetchData();
    } catch (err) {
      console.error('Error completing task:', err);
      setError(`Failed to complete task: ${err.message}`);
    }
  };

  if (loading) {
    return (
      <div style={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)'
      }}>
        <Navbar onLogout={onLogout} />
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          height: '60vh',
          flexDirection: 'column'
        }}>
          <div style={{
            width: '32px',
            height: '32px',
            border: '3px solid #e5e7eb',
            borderTop: '3px solid #3b82f6',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite',
            marginBottom: '1rem'
          }}></div>
          <p style={{ color: '#6b7280', fontSize: '1.125rem' }}>Loading dashboard...</p>
        </div>
        <style>{`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}</style>
      </div>
    );
  }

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
        <div style={{ marginBottom: '2rem' }}>
          <h1 style={{
            fontSize: '2.25rem',
            fontWeight: 'bold',
            color: '#1f2937',
            marginBottom: '0.5rem'
          }}>
            Welcome, {userName} 👋
          </h1>
          <p style={{
            color: '#6b7280',
            fontSize: '1.125rem'
          }}>
            Here's your task overview
          </p>
        </div>

        {error && (
          <div style={{
            backgroundColor: '#fef2f2',
            color: '#dc2626',
            padding: '1rem',
            borderRadius: '8px',
            marginBottom: '2rem',
            borderLeft: '4px solid #dc2626'
          }}>
            {error}
          </div>
        )}

        {/* Summary Cards */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1.5rem',
          marginBottom: '2rem'
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '1.5rem',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: '1px solid #e5e7eb'
          }}>
            <h3 style={{
              fontSize: '0.875rem',
              fontWeight: '600',
              color: '#6b7280',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              marginBottom: '0.5rem'
            }}>📋 Total Tasks</h3>
            <p style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: '#1f2937'
            }}>{summary.total_tasks}</p>
          </div>

          <div style={{
            backgroundColor: 'white',
            padding: '1.5rem',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: '1px solid #e5e7eb'
          }}>
            <h3 style={{
              fontSize: '0.875rem',
              fontWeight: '600',
              color: '#6b7280',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              marginBottom: '0.5rem'
            }}>⏳ Pending</h3>
            <p style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: '#f59e0b'
            }}>{summary.pending_tasks}</p>
          </div>

          <div style={{
            backgroundColor: 'white',
            padding: '1.5rem',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: '1px solid #e5e7eb'
          }}>
            <h3 style={{
              fontSize: '0.875rem',
              fontWeight: '600',
              color: '#6b7280',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              marginBottom: '0.5rem'
            }}>✅ Completed</h3>
            <p style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: '#16a34a'
            }}>{summary.completed_tasks}</p>
          </div>

          <div style={{
            backgroundColor: summary.overdue_tasks > 0 ? '#fef2f2' : 'white',
            padding: '1.5rem',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: summary.overdue_tasks > 0 ? '1px solid #fca5a5' : '1px solid #e5e7eb'
          }}>
            <h3 style={{
              fontSize: '0.875rem',
              fontWeight: '600',
              color: '#6b7280',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              marginBottom: '0.5rem'
            }}>🚨 Overdue</h3>
            <p style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: '#dc2626'
            }}>{summary.overdue_tasks}</p>
          </div>

          <div style={{
            backgroundColor: 'white',
            padding: '1.5rem',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: '1px solid #e5e7eb'
          }}>
            <h3 style={{
              fontSize: '0.875rem',
              fontWeight: '600',
              color: '#6b7280',
              textTransform: 'uppercase',
              letterSpacing: '0.05em',
              marginBottom: '0.5rem'
            }}>💡 Decisions</h3>
            <p style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              color: '#10b981'
            }}>{summary.total_decisions}</p>
          </div>
        </div>

        {/* Tasks Table */}
        <div style={{
          backgroundColor: 'white',
          borderRadius: '12px',
          boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
          border: '1px solid #e5e7eb',
          overflow: 'hidden',
          marginBottom: '2rem'
        }}>
          <div style={{
            padding: '1.5rem',
            borderBottom: '1px solid #e5e7eb',
            background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)'
          }}>
            <h2 style={{
              fontSize: '1.25rem',
              fontWeight: '600',
              color: '#1f2937'
            }}>📋 Your Tasks ({tasks.length})</h2>
          </div>

          {tasks.length === 0 ? (
            <div style={{
              padding: '3rem',
              textAlign: 'center',
              color: '#6b7280'
            }}>
              <p style={{ fontSize: '1.125rem', marginBottom: '0.5rem' }}>No tasks yet</p>
              <p style={{ fontSize: '0.875rem' }}>Go to the <strong>Extract</strong> page to extract tasks from text</p>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{
                width: '100%',
                borderCollapse: 'collapse'
              }}>
                <thead>
                  <tr style={{ backgroundColor: '#f9fafb' }}>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Task</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Owner</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Deadline</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Priority</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Urgency</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Sentiment</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Status</th>
                    <th style={{
                      padding: '0.75rem 1rem',
                      textAlign: 'left',
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: '#374151',
                      borderBottom: '1px solid #e5e7eb'
                    }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {tasks.map((task, index) => (
                    <tr key={task.id || index} style={{
                      borderBottom: '1px solid #f3f4f6',
                      backgroundColor: task.status === 'overdue' ? '#fef2f2' : 'transparent'
                    }}>
                      {/* Task Title */}
                      <td style={{
                        padding: '1rem',
                        fontSize: '0.875rem',
                        color: '#1f2937',
                        maxWidth: '250px'
                      }}>
                        <div style={{ fontWeight: '600' }}>
                          {task.title}
                        </div>
                        {task.description && (
                          <div style={{
                            fontSize: '0.75rem',
                            color: '#6b7280',
                            marginTop: '0.25rem'
                          }}>
                            {task.description.length > 60 ?
                              task.description.substring(0, 60) + '...' :
                              task.description}
                          </div>
                        )}
                      </td>

                      {/* Owner */}
                      <td style={{
                        padding: '1rem',
                        fontSize: '0.875rem',
                        color: '#374151'
                      }}>
                        {task.owner_name ? (
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px',
                            backgroundColor: '#eff6ff',
                            color: '#1d4ed8',
                            padding: '0.25rem 0.5rem',
                            borderRadius: '6px',
                            fontSize: '0.75rem',
                            fontWeight: '500'
                          }}>
                            👤 {task.owner_name}
                          </span>
                        ) : (
                          <span style={{ color: '#9ca3af', fontSize: '0.75rem' }}>Unassigned</span>
                        )}
                      </td>

                      {/* Deadline */}
                      <td style={{
                        padding: '1rem',
                        fontSize: '0.8rem',
                        color: '#374151'
                      }}>
                        {task.deadline ? (
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px',
                            color: task.status === 'overdue' ? '#dc2626' : '#d97706',
                            fontSize: '0.75rem',
                            fontWeight: '500'
                          }}>
                            ⏰ {new Date(task.deadline).toLocaleDateString('en-US', {
                              month: 'short', day: 'numeric', year: 'numeric',
                              hour: '2-digit', minute: '2-digit'
                            })}
                          </span>
                        ) : (
                          <span style={{ color: '#9ca3af', fontSize: '0.75rem' }}>No deadline</span>
                        )}
                      </td>

                      {/* Priority */}
                      <td style={{ padding: '1rem' }}>
                        <span style={{
                          padding: '0.25rem 0.75rem',
                          fontSize: '0.7rem',
                          fontWeight: '600',
                          borderRadius: '9999px',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          backgroundColor:
                            task.priority === 'critical' ? '#7c2d12' :
                            task.priority === 'high' ? '#fef2f2' :
                            task.priority === 'medium' ? '#fef3c7' : '#f0fdf4',
                          color:
                            task.priority === 'critical' ? '#ffffff' :
                            task.priority === 'high' ? '#dc2626' :
                            task.priority === 'medium' ? '#d97706' : '#16a34a'
                        }}>
                          {task.priority || 'medium'}
                        </span>
                      </td>

                      {/* Urgency */}
                      <td style={{ padding: '1rem' }}>
                        <span style={{
                          padding: '0.25rem 0.5rem',
                          fontSize: '0.7rem',
                          fontWeight: '600',
                          borderRadius: '9999px',
                          textTransform: 'uppercase',
                          backgroundColor: task.urgency === 'urgent' ? '#fef2f2' : '#f0fdf4',
                          color: task.urgency === 'urgent' ? '#dc2626' : '#16a34a'
                        }}>
                          {task.urgency === 'urgent' ? '⚡ Urgent' : 'Normal'}
                        </span>
                      </td>

                      {/* Sentiment */}
                      <td style={{ padding: '1rem' }}>
                        <span style={{
                          fontSize: '0.75rem',
                          fontWeight: '500',
                          color:
                            task.sentiment === 'positive' ? '#16a34a' :
                            task.sentiment === 'negative' ? '#dc2626' : '#6b7280'
                        }}>
                          {task.sentiment === 'positive' ? '😊' :
                           task.sentiment === 'negative' ? '😟' : '😐'}{' '}
                          {task.sentiment || 'neutral'}
                        </span>
                      </td>

                      {/* Status */}
                      <td style={{ padding: '1rem' }}>
                        <span style={{
                          padding: '0.25rem 0.75rem',
                          fontSize: '0.7rem',
                          fontWeight: '600',
                          borderRadius: '9999px',
                          textTransform: 'uppercase',
                          letterSpacing: '0.05em',
                          backgroundColor:
                            task.status === 'completed' ? '#f0fdf4' :
                            task.status === 'overdue' ? '#fef2f2' : '#fef3c7',
                          color:
                            task.status === 'completed' ? '#16a34a' :
                            task.status === 'overdue' ? '#dc2626' : '#d97706'
                        }}>
                          {task.status === 'completed' ? '✅ ' :
                           task.status === 'overdue' ? '🚨 ' : '⏳ '}
                          {task.status || 'pending'}
                        </span>
                      </td>

                      {/* Actions */}
                      <td style={{ padding: '1rem' }}>
                        {task.status === 'pending' && (
                          <button
                            onClick={() => handleCompleteTask(task.id)}
                            style={{
                              padding: '0.4rem 0.75rem',
                              fontSize: '0.75rem',
                              fontWeight: '600',
                              color: 'white',
                              backgroundColor: '#16a34a',
                              border: 'none',
                              borderRadius: '6px',
                              cursor: 'pointer',
                              transition: 'background-color 0.2s'
                            }}
                            onMouseOver={(e) => e.target.style.backgroundColor = '#15803d'}
                            onMouseOut={(e) => e.target.style.backgroundColor = '#16a34a'}
                          >
                            ✓ Complete
                          </button>
                        )}
                        {task.status === 'completed' && (
                          <span style={{
                            fontSize: '0.75rem',
                            color: '#16a34a',
                            fontWeight: '500'
                          }}>✓ Done</span>
                        )}
                        {task.status === 'overdue' && (
                          <span style={{
                            fontSize: '0.75rem',
                            color: '#dc2626',
                            fontWeight: '500'
                          }}>⚠ Overdue</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Decisions & Dependencies Row */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: dependencies.length > 0 ? '1fr 1fr' : '1fr',
          gap: '1.5rem'
        }}>
          {/* Decisions */}
          <div style={{
            backgroundColor: 'white',
            borderRadius: '12px',
            boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
            border: '1px solid #e5e7eb',
            overflow: 'hidden'
          }}>
            <div style={{
              padding: '1.5rem',
              borderBottom: '1px solid #e5e7eb',
              background: 'linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%)'
            }}>
              <h2 style={{
                fontSize: '1.25rem',
                fontWeight: '600',
                color: '#1f2937'
              }}>💡 Decisions ({decisions.length})</h2>
            </div>

            {decisions.length === 0 ? (
              <div style={{
                padding: '2rem',
                textAlign: 'center',
                color: '#6b7280',
                fontSize: '0.875rem'
              }}>
                No decisions extracted yet
              </div>
            ) : (
              <div style={{ padding: '1rem' }}>
                {decisions.map((decision, index) => (
                  <div key={decision.id || index} style={{
                    padding: '0.75rem 1rem',
                    borderLeft: '3px solid #10b981',
                    backgroundColor: '#f0fdf4',
                    borderRadius: '0 8px 8px 0',
                    marginBottom: '0.75rem',
                    fontSize: '0.875rem',
                    color: '#065f46',
                    lineHeight: '1.5'
                  }}>
                    {decision.decision_text}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Dependencies */}
          {dependencies.length > 0 && (
            <div style={{
              backgroundColor: 'white',
              borderRadius: '12px',
              boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
              border: '1px solid #e5e7eb',
              overflow: 'hidden'
            }}>
              <div style={{
                padding: '1.5rem',
                borderBottom: '1px solid #e5e7eb',
                background: 'linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%)'
              }}>
                <h2 style={{
                  fontSize: '1.25rem',
                  fontWeight: '600',
                  color: '#1f2937'
                }}>🔗 Dependencies ({dependencies.length})</h2>
              </div>

              <div style={{ padding: '1rem' }}>
                {dependencies.map((dep, index) => (
                  <div key={dep.id || index} style={{
                    padding: '0.75rem 1rem',
                    borderLeft: '3px solid #f59e0b',
                    backgroundColor: '#fffbeb',
                    borderRadius: '0 8px 8px 0',
                    marginBottom: '0.75rem',
                    fontSize: '0.875rem',
                    color: '#92400e',
                    lineHeight: '1.5'
                  }}>
                    <strong>{dep.task_title}</strong> depends on <strong>{dep.depends_on_task_title}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
