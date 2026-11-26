type CheckoutProps = { onClose: () => void };

export default function Checkout({ onClose }: CheckoutProps) {
  return (
    <section>
      <h2>Checkout</h2>
      <label>
        Email address
        <input type="email" placeholder="you@example.com" />
      </label>
      <label>
        Shipping address
        <input type="text" placeholder="Street, city, postal code" />
      </label>
      <button type="submit">Place order</button>
      <button type="button" onClick={onClose}>Back to shop</button>
      <p>You will receive a confirmation email once your order ships.</p>
    </section>
  );
}
