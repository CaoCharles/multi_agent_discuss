'use client';

export default function LoadingSpinner() {
    return (
        <div className="flex flex-col items-center justify-center py-16">
            {/* 動態圓圈動畫 */}
            <div className="relative">
                {/* 外圈 */}
                <div className="w-20 h-20 border-4 border-purple-500/20 rounded-full" />
                {/* 旋轉圈 */}
                <div className="absolute inset-0 w-20 h-20 border-4 border-transparent border-t-purple-500 rounded-full animate-spin" />
                {/* 內圈 */}
                <div className="absolute inset-2 w-16 h-16 border-4 border-transparent border-t-blue-500 rounded-full animate-spin" style={{ animationDirection: 'reverse', animationDuration: '1.5s' }} />
                {/* 中心圈 */}
                <div className="absolute inset-4 w-12 h-12 border-4 border-transparent border-t-cyan-500 rounded-full animate-spin" style={{ animationDuration: '2s' }} />
            </div>

            {/* 文字提示 */}
            <div className="mt-8 text-center">
                <p className="text-lg font-medium text-white mb-2">
                    正在諮詢 AI 專家...
                </p>
                <div className="flex items-center justify-center gap-2 text-sm text-gray-400">
                    <span className="inline-flex items-center gap-1.5">
                        <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                        GPT
                    </span>
                    <span className="text-gray-600">•</span>
                    <span className="inline-flex items-center gap-1.5">
                        <span className="w-2 h-2 bg-orange-500 rounded-full animate-pulse" style={{ animationDelay: '0.2s' }} />
                        Claude
                    </span>
                    <span className="text-gray-600">•</span>
                    <span className="inline-flex items-center gap-1.5">
                        <span className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" style={{ animationDelay: '0.4s' }} />
                        Gemini
                    </span>
                </div>
            </div>

            {/* 載入進度提示 */}
            <div className="mt-6 max-w-xs">
                <div className="h-1 bg-white/10 rounded-full overflow-hidden">
                    <div className="h-full bg-gradient-to-r from-purple-500 via-blue-500 to-cyan-500 rounded-full animate-pulse"
                        style={{
                            width: '60%',
                            animation: 'loading 2s ease-in-out infinite'
                        }}
                    />
                </div>
            </div>

            <style jsx>{`
        @keyframes loading {
          0% { width: 20%; }
          50% { width: 80%; }
          100% { width: 20%; }
        }
      `}</style>
        </div>
    );
}
