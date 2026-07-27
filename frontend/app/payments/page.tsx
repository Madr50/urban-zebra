export default function PaymentsPage() {
  return (
    <main className="shell">
      <section className="card hero-main">
        <span className="eyebrow">Payments</span>
        <h1 className="title" style={{ maxWidth: "14ch" }}>Stars and USDT checkout.</h1>
        <p className="subtext">
          This surface is ready for Telegram Stars billing, USDT wallet settlement, editable price tiers, and seller-specific payment configuration.
        </p>
        <div className="feature-grid">
          <div className="feature-card">
            <strong>Telegram Stars</strong>
            <span>Native premium checkout flow for Telegram users.</span>
          </div>
          <div className="feature-card">
            <strong>USDT</strong>
            <span>Flexible crypto settlement with wallet and network metadata.</span>
          </div>
        </div>
      </section>
    </main>
  );
}
