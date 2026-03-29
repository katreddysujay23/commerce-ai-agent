import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Commerce AI Agent",
  description: "AI-powered commerce assistant",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}