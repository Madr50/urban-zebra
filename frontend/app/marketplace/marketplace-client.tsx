"use client";

import { useEffect, useState } from "react";

import { fetchBootstrap, type BootstrapResponse } from "../../lib/api";
import { getTelegramInitData, isTelegramWebApp } from "../../lib/telegram";

export default function MarketplaceClient() {
  const [bootstrap, setBootstrap] = useState<BootstrapResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const initData = getTelegramInitData();
    if (!isTelegramWebApp() || !initData) {
      setError("Open this page inside Telegram to load personalized marketplace data.");
      return;
    }

    fetchBootstrap(initData)
      .then(setBootstrap)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : "Failed to load marketplace data");
      });
  }, []);

  if (error) {
    return <p className="subtext">{error}</p>;
  }

  if (!bootstrap) {
    return <p className="subtext">Loading featured listings...</p>;
  }

  return (
    <div className="feature-grid" style={{ marginTop: 24 }}>
      {bootstrap.listings.map((listing) => (
        <article className="feature-card" key={listing.id}>
          {listing.cover_image_url ? (
            <img
              alt={listing.title}
              src={listing.cover_image_url}
              style={{ width: "100%", height: 180, objectFit: "cover", borderRadius: 16, marginBottom: 14 }}
            />
          ) : null}
          <strong>{listing.title}</strong>
          <span>{listing.description}</span>
          <div style={{ marginTop: 12, color: "var(--accent)", fontWeight: 700 }}>
            {listing.price_stars ? `${listing.price_stars} Stars` : null}
            {listing.price_usdt ? ` · ${listing.price_usdt} USDT` : null}
          </div>
        </article>
      ))}
    </div>
  );
}
