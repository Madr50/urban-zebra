"use client";

import { useEffect, useState } from "react";

import { fetchBootstrap, type BootstrapResponse } from "../../lib/api";
import { getTelegramInitData, isTelegramWebApp, getTelegramWebApp } from "../../lib/telegram";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

export default function MarketplaceClient() {
  const [bootstrap, setBootstrap] = useState<BootstrapResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [form, setForm] = useState({
    title: "",
    description: "",
    category: "general",
    price_amount: "",
    price_stars: "",
    price_usdt: "",
    cover_image_url: "",
    image_urls: [] as string[],
    stock: "",
  });
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [localPreviews, setLocalPreviews] = useState<string[]>([]);
  const [orderModal, setOrderModal] = useState<{ visible: boolean; listingId?: string; listingTitle?: string }>(
    { visible: false }
  );
  const [previewModalVisible, setPreviewModalVisible] = useState(false);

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

  const MAX_FILES = 6;
  const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024; // 5MB

  async function uploadFile(file: File) {
    const initData = getTelegramInitData();
    const fd = new FormData();
    // append as 'files' to support multiple-file endpoints if needed
    fd.append("files", file);
    const resp = await fetch(`${API_BASE}/api/uploads`, {
      method: "POST",
      body: fd,
      headers: {
        "X-Telegram-Init-Data": initData,
      },
    });
    if (!resp.ok) {
      const text = await resp.text().catch(() => undefined);
      throw new Error(text || `Upload failed: ${resp.status}`);
    }
    const data = await resp.json();
    // response returns { urls: [...] }
    const url = Array.isArray(data.urls) ? data.urls[0] : data.url || (data.urls && data.urls[0]);
    if (!url) throw new Error('Upload did not return a file URL');
    return (API_BASE ? API_BASE.replace(/\/$/, "") : "") + url;
  }

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    const arr = Array.from(files);

    // enforce max files client-side
    if (form.image_urls.length + arr.length > MAX_FILES) {
      setError(`You can upload up to ${MAX_FILES} images. Remove some before adding more.`);
      return;
    }

    try {
      setLoading(true);
      const previews: string[] = arr.map((f) => URL.createObjectURL(f));
      setLocalPreviews((p) => p.concat(previews));
      // upload each file with size check
      const uploaded: string[] = [];
      for (const f of arr) {
        if (f.size > MAX_FILE_SIZE_BYTES) {
          throw new Error(`${f.name} exceeds max file size of ${MAX_FILE_SIZE_BYTES / (1024 * 1024)} MB`);
        }
        const url = await uploadFile(f);
        uploaded.push(url);
      }
      setForm((s) => ({ ...s, image_urls: s.image_urls.concat(uploaded), cover_image_url: s.cover_image_url || uploaded[0] }));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  async function openPreviewModal(e: React.FormEvent) {
    e.preventDefault();
    setPreviewModalVisible(true);
  }

  async function publishListing() {
    if (!bootstrap) return;
    setLoading(true);
    const initData = getTelegramInitData();
    try {
      const resp = await fetch(`${API_BASE}/api/listings`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Telegram-Init-Data": initData,
        },
        body: JSON.stringify({
          title: form.title,
          description: form.description,
          category: form.category,
          price_amount: form.price_amount,
          price_stars: form.price_stars || null,
          price_usdt: form.price_usdt || null,
          cover_image_url: form.cover_image_url || null,
          image_urls: form.image_urls || [],
          stock: form.stock ? parseInt(form.stock, 10) : null,
        }),
      });
      if (!resp.ok) throw new Error(`Create failed: ${resp.status}`);
      const newBootstrap = await fetchBootstrap(initData);
      setBootstrap(newBootstrap);
      setForm({ title: "", description: "", category: "general", price_amount: "", price_stars: "", price_usdt: "", cover_image_url: "", image_urls: [], stock: "" });
      setLocalPreviews([]);
      setPreviewModalVisible(false);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  async function confirmCreateOrder(listingId: string, listingTitle: string) {
    setOrderModal({ visible: true, listingId, listingTitle });
  }

  async function doCreateOrder(listingId?: string) {
    if (!bootstrap || !listingId) return;
    const initData = getTelegramInitData();
    setLoading(true);
    try {
      const resp = await fetch(`${API_BASE}/api/orders`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Telegram-Init-Data": initData,
        },
        body: JSON.stringify({ listing_id: listingId }),
      });
      if (!resp.ok) {
        const text = await resp.text();
        throw new Error(text || `Order failed: ${resp.status}`);
      }
      const data = await resp.json();
      const callback = `chat:open:${data.id}`;

      const webapp = getTelegramWebApp();
      if (webapp && webapp.MainButton) {
        try {
          webapp.MainButton.setText("Open Secure Chat");
          webapp.MainButton.show();
          webapp.MainButton.onClick(() => {
            try {
              navigator.clipboard.writeText(callback);
              alert("Callback copied to clipboard: " + callback + " — paste it into the bot chat to open the secure room.");
            } catch (e) {}
          });
        } catch (e) {
          // ignore
        }
      }

      const newBootstrap = await fetchBootstrap(initData);
      setBootstrap(newBootstrap);
      setOrderModal({ visible: false });
      // small toast fallback
      alert("Order created. Use the Secure Chat action to start escrow communication.");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  if (error) {
    return <p className="subtext">{error}</p>;
  }

  if (!bootstrap) {
    return <p className="subtext">Loading featured listings...</p>;
  }

  return (
    <div>
      {(bootstrap.user.role === "seller" || bootstrap.user.role === "admin") ? (
        <form className="card panel create-form" onSubmit={openPreviewModal} style={{ marginBottom: 18 }}>
          <h3>Create listing</h3>
          <div style={{ display: "grid", gap: 8 }}>
            <input placeholder="Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
            <input placeholder="Category" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} />
            <input placeholder="Price amount (e.g. 9.99)" value={form.price_amount} onChange={(e) => setForm({ ...form, price_amount: e.target.value })} />
            <div style={{ display: 'flex', gap: 8 }}>
              <input placeholder="Price (Stars)" value={form.price_stars} onChange={(e) => setForm({ ...form, price_stars: e.target.value })} />
              <input placeholder="Price (USDT)" value={form.price_usdt} onChange={(e) => setForm({ ...form, price_usdt: e.target.value })} />
            </div>
            <div>
              <input type="file" accept="image/*" multiple onChange={handleFileChange} />
              <div style={{ display: 'flex', gap: 8, marginTop: 8, overflowX: 'auto' }}>
                {localPreviews.map((p, i) => (
                  <div key={p} style={{ position: 'relative' }}>
                    <img src={p} alt={`preview-${i}`} style={{ width: 120, height: 80, objectFit: 'cover', borderRadius: 8 }} />
                  </div>
                ))}
              </div>
            </div>
            <textarea placeholder="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
            <input placeholder="Stock" value={form.stock} onChange={(e) => setForm({ ...form, stock: e.target.value })} />
            <div>
              <button className="cta" type="submit" disabled={loading}>
                Create listing
              </button>
            </div>
          </div>
        </form>
      ) : (
        <div className="card panel">
          <p className="subtext">You must be a seller or admin to create listings.</p>
        </div>
      )}

      <div className="feature-grid" style={{ marginTop: 24 }}>
        {bootstrap.listings.map((listing) => (
          <article className="listing-card" key={listing.id}>
            {listing.cover_image_url ? (
              <img className="listing-image" alt={listing.title} src={listing.cover_image_url} />
            ) : null}
            <div>
              <div className="listing-meta">
                <strong style={{ fontSize: 16 }}>{listing.title}</strong>
                <div className="price-badge">{listing.price_stars ? `${listing.price_stars}★` : listing.price_usdt ? `${listing.price_usdt} USDT` : `${listing.price_amount} ${listing.currency}`}</div>
              </div>
              <div style={{ marginTop: 8 }} className="small-muted">{listing.description}</div>
              <div className="card-actions">
                <button className="cta" onClick={() => confirmCreateOrder(listing.id, listing.title)} disabled={loading}>
                  Buy / Open Order
                </button>
                <button className="cta-secondary" onClick={() => { navigator.clipboard.writeText(listing.id); alert('Listing ID copied'); }}>
                  Copy ID
                </button>
              </div>
            </div>
          </article>
        ))}
      </div>

      {orderModal.visible ? (
        <div className="modal-overlay">
          <div className="modal card">
            <h3>Confirm Order</h3>
            <p style={{ color: 'var(--muted)' }}>You are about to open an order for:</p>
            <strong style={{ marginTop: 8 }}>{orderModal.listingTitle}</strong>
            <div style={{ marginTop: 14, display: 'flex', gap: 8 }}>
              <button className="cta" onClick={() => doCreateOrder(orderModal.listingId)} disabled={loading}>Confirm & Open Secure Chat</button>
              <button className="cta-secondary" onClick={() => setOrderModal({ visible: false })} disabled={loading}>Cancel</button>
            </div>
          </div>
        </div>
      ) : null}

      {previewModalVisible ? (
        <div className="modal-overlay">
          <div className="modal card">
            <h3>Preview Listing</h3>
            <div style={{ display: 'grid', gap: 12 }}>
              {form.image_urls.length > 0 ? (
                <div style={{ display: 'flex', gap: 8, overflowX: 'auto' }}>
                  {form.image_urls.map((u) => (
                    <img key={u} src={u} alt="img" style={{ width: 140, height: 100, objectFit: 'cover', borderRadius: 8 }} />
                  ))}
                </div>
              ) : null}
              <strong>{form.title}</strong>
              <div style={{ color: 'var(--muted)' }}>{form.description}</div>
              <div style={{ display: 'flex', gap: 8 }}>
                <div className="price-badge">{form.price_stars ? `${form.price_stars}★` : form.price_usdt ? `${form.price_usdt} USDT` : `${form.price_amount}`}</div>
              </div>
              <div style={{ display: 'flex', gap: 8 }}>
                <button className="cta" onClick={() => publishListing()} disabled={loading}>Publish Listing</button>
                <button className="cta-secondary" onClick={() => setPreviewModalVisible(false)} disabled={loading}>Edit</button>
              </div>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
