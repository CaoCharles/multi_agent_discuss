'use client';

import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { ModelResponse } from '@/lib/api';

interface ModelCardProps {
    modelName: string;
    icon: string;
    gradientFrom: string;
    gradientTo: string;
    response: ModelResponse;
}

export default function ModelCard({
    modelName,
    icon,
    gradientFrom,
    gradientTo,
    response
}: ModelCardProps) {
    const [isExpanded, setIsExpanded] = useState(false);

    // 信心度顏色
    const getConfidenceColor = (confidence: number) => {
        if (confidence >= 0.8) return 'text-green-400';
        if (confidence >= 0.5) return 'text-yellow-400';
        return 'text-red-400';
    };

    // 信心度背景
    const getConfidenceBg = (confidence: number) => {
        if (confidence >= 0.8) return 'bg-green-500/20';
        if (confidence >= 0.5) return 'bg-yellow-500/20';
        return 'bg-red-500/20';
    };

    const hasError = !!response.error;
    const confidencePercent = Math.round(response.confidence * 100);

    return (
        <div className={`
      relative overflow-hidden rounded-2xl 
      bg-gradient-to-br from-white/5 to-white/[0.02]
      border border-white/10 
      backdrop-blur-xl
      transition-all duration-300 hover:border-white/20 hover:shadow-lg
      ${hasError ? 'opacity-60' : ''}
    `}>
            {/* 頂部漸層條 */}
            <div className={`h-1 bg-gradient-to-r ${gradientFrom} ${gradientTo}`} />

            {/* 標題區 */}
            <div className="p-4 border-b border-white/5">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <span className="text-2xl">{icon}</span>
                        <h3 className="text-lg font-semibold text-white">{modelName}</h3>
                    </div>

                    {/* 信心度指示器 */}
                    {!hasError && (
                        <div className={`
              px-3 py-1 rounded-full text-sm font-medium
              ${getConfidenceBg(response.confidence)} ${getConfidenceColor(response.confidence)}
            `}>
                            {confidencePercent}%
                        </div>
                    )}

                    {hasError && (
                        <span className="px-3 py-1 rounded-full text-sm font-medium bg-red-500/20 text-red-400">
                            錯誤
                        </span>
                    )}
                </div>
            </div>

            {/* 內容區 */}
            <div className="p-4">
                {hasError ? (
                    <div className="text-red-400 text-sm">
                        <p className="font-medium mb-1">⚠️ 發生錯誤</p>
                        <p className="text-gray-400">{response.error}</p>
                    </div>
                ) : (
                    <>
                        {/* 回答內容 */}
                        <div className={`
              prose prose-invert prose-sm max-w-none
              ${isExpanded ? '' : 'line-clamp-6'}
            `}>
                            <ReactMarkdown remarkPlugins={[remarkGfm]}>
                                {response.answer || '（無回答）'}
                            </ReactMarkdown>
                        </div>

                        {/* 展開/收合按鈕 */}
                        {response.answer && response.answer.length > 300 && (
                            <button
                                onClick={() => setIsExpanded(!isExpanded)}
                                className="mt-3 text-sm text-purple-400 hover:text-purple-300 transition-colors"
                            >
                                {isExpanded ? '收合 ▲' : '展開更多 ▼'}
                            </button>
                        )}

                        {/* 假設列表 */}
                        {response.assumptions.length > 0 && (
                            <div className="mt-4 pt-4 border-t border-white/5">
                                <p className="text-xs text-gray-400 mb-2">📋 假設條件：</p>
                                <ul className="text-xs text-gray-300 space-y-1">
                                    {response.assumptions.slice(0, 3).map((assumption, idx) => (
                                        <li key={idx} className="flex items-start gap-2">
                                            <span className="text-purple-400">•</span>
                                            <span>{assumption}</span>
                                        </li>
                                    ))}
                                    {response.assumptions.length > 3 && (
                                        <li className="text-gray-500">...還有 {response.assumptions.length - 3} 項</li>
                                    )}
                                </ul>
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    );
}
