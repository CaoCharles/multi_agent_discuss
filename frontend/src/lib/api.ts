// API types matching the backend response structure

export interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

export interface ModelResponse {
    answer: string;
    assumptions: string[];
    confidence: number;
    error: string | null;
    raw_response: string | null;
}

export interface DebugInfo {
    gpt: ModelResponse;
    claude: ModelResponse;
    gemini: ModelResponse;
    aggregator_note: string;
}

export interface ChatResponse {
    final_answer: string;
    debug: DebugInfo;
}

export interface ChatRequest {
    user_id?: string;
    message: string;
    history?: ChatMessage[];
}

// API base URL - 後端伺服器位址
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';

/**
 * 呼叫 Multi-LLM Chat API
 */
export async function sendChatMessage(message: string): Promise<ChatResponse> {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message } as ChatRequest),
    });

    if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
}
