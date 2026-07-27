import MarketplaceClient from "./marketplace-client";

export default function MarketplacePage() {
  return (
    <main className="shell">
      <section className="card hero-main">
        <span className="eyebrow">Marketplace</span>
        <h1 className="title" style={{ maxWidth: "14ch" }}>Curated digital inventory.</h1>
        <p className="subtext">This view now pulls live listings from the backend after Telegram Web App auth is validated.</p>
        <MarketplaceClient />
      </section>
    </main>
  );
}
