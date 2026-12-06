import { useState, useCallback, useRef } from 'react';
import { WaterAIAPI } from '../services/api';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  requiresApproval?: boolean;
  proposal?: { tool: string; args: Record<string, any> };
  innerMonologue?: string;
}

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isRecording, setIsRecording] = useState(false);

  const sessionUuid = useState(() => 
    `session-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
  )[0];

  const api = useRef(new WaterAIAPI(sessionUuid)).current;

  const addMessage = useCallback((role: Message['role'], content: string, extra?: Partial<Message>) => {
    const newMessage: Message = {
      id: `msg-${Date.now()}-${Math.random()}`,
      role,
      content,
      timestamp: new Date(),
      ...extra,
    };
    setMessages((prev) => [...prev, newMessage]);
  }, []);

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim()) return;

    addMessage('user', text);
    setIsLoading(true);
    setError(null);

    try {
      const response = await api.sendMessage(text);

      if (response.status === 'AWAITING_USER_APPROVAL') {
        addMessage(
          'assistant',
          response.speech_hint || 'I need your approval to proceed.',
          {
            requiresApproval: true,
            proposal: response.proposal,
            innerMonologue: response.inner_monologue,
          }
        );
      } else {
        addMessage('assistant', response.text || 'I processed your request.');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error';
      setError(errorMessage);
      addMessage('assistant', `Connection failed: ${errorMessage}. Is the backend running?`);
    } finally {
      setIsLoading(false);
    }
  }, [addMessage, api]);

  const handleApproval = useCallback(async (
    messageId: string,
    isApproved: boolean
  ) => {
    const message = messages.find((m) => m.id === messageId);
    if (!message?.proposal) return;

    setIsLoading(true);
    try {
      const response = await api.approveAction(
        message.proposal.tool,
        message.proposal.args,
        isApproved
      );
      
      if (isApproved) {
        addMessage('assistant', response.text || 'Action completed successfully.');
      } else {
        addMessage('assistant', 'Action cancelled.');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Approval failed';
      setError(errorMessage);
      addMessage('assistant', `Error: ${errorMessage}`);
    } finally {
      setIsLoading(false);
    }
  }, [messages, addMessage, api]);

  const handleVoiceRecording = useCallback(async (audioBlob: Blob) => {
    setIsLoading(true);
    try {
      const transcription = await api.transcribeVoice(audioBlob);
      addMessage('user', `[Voice] ${transcription}`);
      
      // Auto-send the transcribed message
      await sendMessage(transcription);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Voice transcription failed';
      setError(errorMessage);
      addMessage('assistant', `Voice error: ${errorMessage}`);
    } finally {
      setIsLoading(false);
    }
  }, [addMessage, sendMessage, api]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  return {
    messages,
    isLoading,
    error,
    isRecording,
    setIsRecording,
    sendMessage,
    handleApproval,
    handleVoiceRecording,
    clearMessages,
  };
}