const BASE_URL = 'http://127.0.0.1:8000';

async function makeRequest(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        // Crucial for managing session cookies across origins
        credentials: 'include' 
    };

    if (data && method !== 'GET') {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(`${BASE_URL}${endpoint}`, options);
    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || result.message || 'Something went wrong');
    }
    return result;
}
