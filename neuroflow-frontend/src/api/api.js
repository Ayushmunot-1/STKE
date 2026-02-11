const API_BASE_URL = 'http://127.0.0.1:8000';

class ApiService {
  getToken() {
    return localStorage.getItem('token');
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const token = this.getToken();
    
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
        ...options.headers,
      },
      ...options,
    };

    const response = await fetch(url, config);
    
    // If unauthorized, clear token and redirect to login
    if (response.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user_name');
      localStorage.removeItem('user_email');
      window.location.href = '/';
      throw new Error('Session expired. Please login again.');
    }

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }
    
    return response.json();
  }

  // Auth endpoints (no token needed)
  async register(userData) {
    return this.request('/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  async login(credentials) {
    return this.request('/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    });
  }

  // Task endpoints (token required)
  async getTasks() {
    return this.request('/tasks');
  }

  async getFilteredTasks(filters) {
    const params = new URLSearchParams(filters);
    return this.request(`/tasks/filter?${params}`);
  }

  async completeTask(taskId) {
    return this.request(`/tasks/${taskId}/complete`, {
      method: 'PUT',
    });
  }

  // Extract endpoint (token required)
  async extractFromText(data) {
    return this.request('/extract', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Decision endpoints (token required)
  async getDecisions() {
    return this.request('/decisions');
  }

  // Analytics endpoint (token required)
  async getSummary() {
    return this.request('/analytics/summary');
  }

  // Dependencies endpoint (token required)
  async getDependencies() {
    return this.request('/dependencies');
  }
}

export default new ApiService();
