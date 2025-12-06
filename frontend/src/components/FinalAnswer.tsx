'use client';

import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface FinalAnswerProps {
    answer: string;
    aggregatorNote?: string;
}

export default function FinalAnswer({ answer, aggregatorNote }: FinalAnswerProps) {
    return (
        <div className="relative">
            {/* 背景發光效果 */}
            <div className="absolute -inset-1 bg-gradient-to-r from-purple-600 via-blue-600 to-cyan-600 rounded-3xl blur-xl opacity-30" />

            {/* 主卡片 */}
            <div className="relative rounded-2xl bg-gradient-to-br from-gray-900/90 to-gray-900/70 border border-white/10 backdrop-blur-xl overflow-hidden">
                {/* 頂部漸層條 */}
                <div className="h-1.5 bg-gradient-to-r from-purple-500 via-blue-500 to-cyan-500" />

                {/* 標題區 */}
                <div className="px-6 py-4 border-b border-white/5 bg-white/[0.02]">
                    <div className="flex items-center gap-3">
                        <span className="text-3xl">✨</span>
                        <div>
                            <h2 className="text-xl font-bold text-white">最終整合回答</h2>
                            <p className="text-sm text-gray-400">綜合 GPT、Claude、Gemini 三方觀點</p>
                        </div>
                    </div>
                </div>

                {/* 內容區 */}
                <div className="p-6">
                    <div className="prose prose-invert prose-lg max-w-none
                          prose-headings:text-white prose-headings:font-semibold
                          prose-p:text-gray-300 prose-p:leading-relaxed
                          prose-li:text-gray-300
                          prose-strong:text-white
                          prose-code:text-purple-400 prose-code:bg-purple-500/10 prose-code:px-1 prose-code:rounded
                          prose-pre:bg-black/30 prose-pre:border prose-pre:border-white/10
                          prose-a:text-blue-400 prose-a:no-underline hover:prose-a:underline
                          prose-hr:border-white/10">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {answer}
                        </ReactMarkdown>
                    </div>
                </div>

                {/* 底部備註 */}
                {aggregatorNote && (
                    <div className="px-6 py-3 bg-white/[0.02] border-t border-white/5">
                        <p className="text-xs text-gray-500 flex items-center gap-2">
                            <span>📝</span>
                            <span className="line-clamp-2">{aggregatorNote}</span>
                        </p>
                    </div>
                )}
            </div>
        </div>
    );
}
