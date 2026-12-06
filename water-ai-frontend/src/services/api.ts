type ChatResponse = {
  status: string;
  text: string;
  [key: string]: any;
};

const API_BASE_URL = 'http://localhost:8000';

export class WaterAIAPI {
  private sessionUuid: string;
  private username: string;

  constructor(sessionUuid: string, username: string = 'Temitope') {
    this.sessionUuid = sessionUuid;
    this.username = username;
  }

  async sendMessage(message: string): Promise<ChatResponse> {
    const url = `${API_BASE_URL}/chat/${this.sessionUuid}?message=${encodeURIComponent(message)}&username=${this.username}`;
    
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  async approveAction(
    toolName: string,
    toolArgs: Record<string, any>,
    isApproved: boolean
  ): Promise<ChatResponse> {
    if (!isApproved) {
      return {
        status: 'DENIED',
        text: 'Action cancelled by user.',
      };
    }

    const response = await fetch(
      `${API_BASE_URL}/approve/${this.sessionUuid}?username=${this.username}`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          tool_name: toolName,
          tool_args: toolArgs,
        }),
      }
    );

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  async transcribeVoice(audioBlob: Blob): Promise<string> {
    const formData = new FormData();
    formData.append('file', audioBlob, 'recording.wav');

    const response = await fetch(
      `${API_BASE_URL}/voice/transcribe?username=${this.username}`,
      {
        method: 'POST',
        body: formData,
      }
    );

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data.text;
  }
}