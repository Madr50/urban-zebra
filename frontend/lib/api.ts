export type ListingCard = {
  id: string;
  title: string;
  category: string;
  description: string;
  price_amount: string;
  price_stars?: string | null;
  price_usdt?: string | null;
  currency: string;
  image_urls: string[];
  cover_image_url?: string | null;
  is_featured: boolean;
  stock?: number | null;
  seller_wallet_network?: string | null;
  seller_wallet_address?: string | null;
};

export type BootstrapResponse = {
  user: {
    id: string;
    telegram_id: number;
    username?: string | null;
    first_name?: string | null;
    last_name?: string | null;
  };
  listings: ListingCard[];
  server_time: string;
};

function getApiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
}

export async function fetchBootstrap(initData: string): Promise<BootstrapResponse> {
  const response = await fetch(`${getApiBaseUrl()}/api/webapp/bootstrap`, {
    headers: {
      "X-Telegram-Init-Data": initData,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(`Bootstrap request failed: ${response.status}`);
  }

  return response.json() as Promise<BootstrapResponse>;
}

export async function fetchListings(): Promise<ListingCard[]> {
  const response = await fetch(`${getApiBaseUrl()}/api/listings`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Listings request failed: ${response.status}`);
  }
  return response.json() as Promise<ListingCard[]>;
}
