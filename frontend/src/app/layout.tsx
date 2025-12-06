import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Multi-LLM Chat | 多模型智慧討論系統",
  description: "整合 GPT、Claude、Gemini 三大 AI 的智慧討論系統，提供多角度的問題解答。",
  keywords: ["AI", "LLM", "GPT", "Claude", "Gemini", "聊天", "問答"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="zh-TW">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
