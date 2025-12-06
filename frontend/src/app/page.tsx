'use client';

import { useState } from 'react';
import ChatInput from '@/components/ChatInput';
import ModelCard from '@/components/ModelCard';
import FinalAnswer from '@/components/FinalAnswer';
import LoadingSpinner from '@/components/LoadingSpinner';
import { sendChatMessage, type ChatResponse } from '@/lib/api';

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [response, setResponse] = useState<ChatResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<string>('');

  const handleSubmit = async (message: string) => {
    setIsLoading(true);
    setError(null);
    setCurrentQuestion(message);
    setResponse(null);

    try {
      const result = await sendChatMessage(message);
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : '發生未知錯誤');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-gray-950">
      {/* 背景裝飾 */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500/20 rounded-full blur-3xl" />
        <div className="absolute top-1/2 -left-40 w-80 h-80 bg-blue-500/20 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 right-1/3 w-80 h-80 bg-cyan-500/20 rounded-full blur-3xl" />
      </div>

      {/* 主內容 */}
      <div className="relative max-w-6xl mx-auto px-4 py-8">
        {/* 標題區 */}
        <header className="text-center mb-12">
          <h1 className="text-4xl md:text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 via-blue-400 to-cyan-400 mb-4">
            Multi-LLM Chat
          </h1>
          <p className="text-gray-400 text-lg">
            多模型智慧討論系統 — 整合 GPT、Claude、Gemini 三大 AI 的觀點
          </p>
        </header>

        {/* 輸入區 */}
        <div className="mb-8">
          <ChatInput onSubmit={handleSubmit} isLoading={isLoading} />
        </div>

        {/* 錯誤訊息 */}
        {error && (
          <div className="mb-8 p-4 bg-red-500/10 border border-red-500/30 rounded-xl text-red-400">
            <p className="flex items-center gap-2">
              <span>⚠️</span>
              <span>{error}</span>
            </p>
          </div>
        )}

        {/* 載入中 */}
        {isLoading && <LoadingSpinner />}

        {/* 結果顯示 */}
        {response && !isLoading && (
          <div className="space-y-8 animate-fadeIn">
            {/* 當前問題 */}
            {currentQuestion && (
              <div className="p-4 bg-white/5 rounded-xl border border-white/10">
                <p className="text-sm text-gray-400 mb-1">您的問題：</p>
                <p className="text-white">{currentQuestion}</p>
              </div>
            )}

            {/* 三個模型的回答 */}
            <div>
              <h2 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                <span>🤖</span>
                <span>各模型回答</span>
              </h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <ModelCard
                  modelName="GPT"
                  icon="🟢"
                  gradientFrom="from-green-500"
                  gradientTo="to-emerald-600"
                  response={response.debug.gpt}
                />
                <ModelCard
                  modelName="Claude"
                  icon="🟠"
                  gradientFrom="from-orange-500"
                  gradientTo="to-amber-600"
                  response={response.debug.claude}
                />
                <ModelCard
                  modelName="Gemini"
                  icon="🔵"
                  gradientFrom="from-blue-500"
                  gradientTo="to-cyan-600"
                  response={response.debug.gemini}
                />
              </div>
            </div>

            {/* 最終整合回答 */}
            <div>
              <FinalAnswer
                answer={response.final_answer}
                aggregatorNote={response.debug.aggregator_note}
              />
            </div>
          </div>
        )}

        {/* 初始狀態提示 */}
        {!response && !isLoading && !error && (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">💬</div>
            <p className="text-gray-400 text-lg mb-2">
              輸入問題開始與多個 AI 對話
            </p>
            <p className="text-gray-500 text-sm">
              系統會同時諮詢 GPT、Claude、Gemini，並整合最佳答案給您
            </p>
          </div>
        )}

        {/* 頁尾 */}
        <footer className="mt-16 text-center text-gray-500 text-sm">
          <p>Multi-LLM Discussion Backend © 2025</p>
        </footer>
      </div>
    </div>
  );
}
