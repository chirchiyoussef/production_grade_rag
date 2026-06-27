import { useState } from 'react';
import axios from 'axios';

function App() {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState('');

  const handleChat = async () => {
    try {
      const res = await axios.post('http://127.0.0.1:8000/chat', { query });
      setResponse(res.data.response);
    } catch (error) {
      setResponse("Error: Could not connect to the backend.");
    }
  };

  return (
    <div style={{ padding: '50px' }}>
      <h1>EU AI Act Assistant</h1>
      <input 
        value={query} 
        onChange={(e) => setQuery(e.target.value)} 
        placeholder="Ask a question..."
        style={{ width: '300px', padding: '10px' }}
      />
      <button onClick={handleChat} style={{ marginLeft: '10px', padding: '10px' }}>
        Submit
      </button>
      <div style={{ marginTop: '20px', whiteSpace: 'pre-wrap' }}>
        <strong>Answer:</strong> {response}
      </div>
    </div>
  );
}

export default App;