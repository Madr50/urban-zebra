import type { ReactNode } from "react";

import { Inter, Space_Grotesk } from "next/font/google";

import "./globals.css";
import TelegramBootstrap from "./telegram-bootstrap";

const inter = Inter({ subsets: ["latin", "cyrillic", "arabic"], variable: "--font-inter" });
const spaceGrotesk = Space_Grotesk({ subsets: ["latin"], variable: "--font-display" });

export const metadata = {
  title: "P2P Marketplace Mini App",
  description: "Premium Telegram Web App for a secure P2P marketplace",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className={`${inter.variable} ${spaceGrotesk.variable}`}>
        <TelegramBootstrap />
        {children}
      </body>
    </html>
  );
}
