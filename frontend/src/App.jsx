import { useState } from 'react';
import axios from 'axios';

function App() {
  const [amount, setAmount] = useState('');
  const [message, setMessage] = useState('');

  const handlePayment = async (e) => {
    e.preventDefault();
    try {
      const response = await axios.post('/api/payment/initiate/', { amount });
      window.location.href = response.data.redirect_url;  // Redirect to SSLCommerz gateway
    } catch (error) {
      setMessage('Payment initiation failed');
    }
  };

  return (
    <div>
      <h1>SSLCommerz Payment</h1>
      <form onSubmit={handlePayment}>
        <input
          type="number"
          value={amount}
          onChange={(e) => setAmount(e.target.value)}
          placeholder="Enter amount"
          required
        />
        <button type="submit">Pay Now</button>
      </form>
      {message && <p>{message}</p>}
    </div>
  );
}

export default App;