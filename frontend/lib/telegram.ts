export type TelegramWebApp = {
  initData: string;
  initDataUnsafe?: Record<string, unknown>;
  ready(): void;
  expand(): void;
  MainButton: {
    show(): void;
    hide(): void;
    setText(text: string): void;
    onClick(handler: () => void): void;
    offClick(handler: () => void): void;
  };
};

declare global {
  interface Window {
    Telegram?: {
      WebApp?: TelegramWebApp;
    };
  }
}

export function getTelegramWebApp(): TelegramWebApp | null {
  if (typeof window === "undefined") {
    return null;
  }
  return window.Telegram?.WebApp ?? null;
}

export function getTelegramInitData(): string {
  return getTelegramWebApp()?.initData ?? "";
}

export function isTelegramWebApp(): boolean {
  return getTelegramWebApp() !== null;
}

export function bootstrapTelegramWebApp(): void {
  const webApp = getTelegramWebApp();
  if (!webApp) {
    return;
  }

  webApp.ready();
  webApp.expand();
}
