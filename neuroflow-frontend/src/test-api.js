// Simple test to check if API is working
const testAPI = async () => {
  try {
    console.log('Testing API connection...');
    
    // Test home endpoint
    const response = await fetch('http://127.0.0.1:8000/');
    const data = await response.json();
    console.log('✅ Home endpoint works:', data);
    
    // Test registration
    const registerData = {
      name: 'Test User Frontend',
      email: 'testfrontend@example.com',
      password: 'testpass123',
      role: 'member'
    };
    
    const registerResponse = await fetch('http://127.0.0.1:8000/register', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(registerData)
    });
    
    if (registerResponse.ok) {
      const registerResult = await registerResponse.json();
      console.log('✅ Registration works:', registerResult);
    } else {
      const errorText = await registerResponse.text();
      console.log('❌ Registration failed:', registerResponse.status, errorText);
    }
    
  } catch (error) {
    console.error('❌ API test failed:', error);
  }
};

// Run the test
testAPI();