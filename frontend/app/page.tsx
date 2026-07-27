export default function HomePage() {
  return (
    <main className="shell">
      <section className="hero-grid">
        <div className="stacked">
          <div className="card hero-main">
            <span className="eyebrow">Enterprise Telegram Marketplace</span>
            <h1 className="title">Secure P2P trading, made to feel premium.</h1>
            <p className="subtext">
              A Telegram-native marketplace for digital assets with anonymous escrow chat, multi-language support, Stars and USDT checkout, and an interface designed to feel like a flagship product instead of a bot wrapper.
            </p>
            <div className="cta-row">
              <a className="cta" href="/marketplace">Open Marketplace</a>
              <a className="cta-secondary" href="/chat/demo-room">Open Secure Chat</a>
            </div>
            <div className="stats">
              <div className="stat">
                <strong>24/7</strong>
                <span>Escrow relay uptime target</span>
              </div>
              <div className="stat">
                <strong>0%</strong>
                <span>Direct identity exposure in chat</span>
              </div>
              <div className="stat">
                <strong>100%</strong>
                <span>Admin-visible audit trail</span>
              </div>
            </div>
          </div>

          <div className="card panel">
            <h2>What the platform now supports</h2>
            <div className="feature-grid">
              <div className="feature-card">
                <strong>Stars + USDT</strong>
                <span>Listings can carry separate price snapshots, wallet metadata, and method-specific checkout flows.</span>
              </div>
              <div className="feature-card">
                <strong>Product Media</strong>
                <span>Upload cover images and gallery URLs for polished product presentation.</span>
              </div>
              <div className="feature-card">
                <strong>Multilingual UX</strong>
                <span>Bot responses ship with a locale catalog for Arabic, English, Spanish, French, German, Russian, Turkish, Portuguese, Hindi, Urdu, and Persian.</span>
              </div>
              <div className="feature-card">
                <strong>Promo Broadcasts</strong>
                <span>Admins can push hype messages and featured listings to the bot and official channel.</span>
              </div>
            </div>
          </div>
        </div>

        <aside className="stacked">
          <div className="card panel">
            <h2>Product Spine</h2>
            <div className="flow">
              <div className="flow-item">
                Listings
                <small>Sell accounts, digital products, and other verified assets with structured metadata.</small>
              </div>
              <div className="flow-item">
                Secure Chat
                <small>Anonymous buyer-seller conversation routed through the bot and logged for disputes.</small>
              </div>
              <div className="flow-item">
                Admin Control
                <small>Review chats, manage disputes, moderate listings, and release escrow with full auditability.</small>
              </div>
            </div>
          </div>

          <div className="card panel mini-app-banner">
            <h2>Telegram Mini App</h2>
            <p className="subtext" style={{ fontSize: 15, margin: 0 }}>
              Built to feel native inside Telegram with smooth gradients, glass surfaces, premium spacing, and room for future checkout and seller tools.
            </p>
          </div>
        </aside>
      </section>
    </main>
  );
}
