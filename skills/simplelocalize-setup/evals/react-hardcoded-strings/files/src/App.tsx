import { useState } from 'react';
import Checkout from './components/Checkout';

export default function App() {
  const [cartOpen, setCartOpen] = useState(false);

  return (
    <main>
      <header>
        <h1>Welcome to Shop</h1>
        <p>Fresh coffee beans, roasted every week.</p>
        <button onClick={() => setCartOpen(true)}>View cart</button>
      </header>
      {cartOpen ? <Checkout onClose={() => setCartOpen(false)} /> : <p>Your cart is empty.</p>}
      <footer>Free shipping on orders over $50</footer>
    </main>
  );
}
