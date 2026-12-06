import React from 'react';
import { Command, Mic } from 'lucide-react';

interface HeaderProps {
  isRecording: boolean;
  onToggleRecording: () => void;
}

export const Header: React.FC<HeaderProps> = ({ isRecording, onToggleRecording }) => {
  return (
    <header className="border-b border-white/10 flex relative z-10 px-8 justify-between items-center shrink-0 h-16 bg-[#040006]/80 backdrop-blur-md">
      {/* Logo */}
      <div className="flex items-center gap-5 min-w-[280px]">
        <div>
          <div className="font-serif text-xl leading-none tracking-[0.18em] text-white">
            WATER / AI
          </div>
          <div className="font-mono text-white/40 text-[9px] tracking-[0.2em] mt-1">
            EXECUTIVE INTELLIGENCE SYSTEM
          </div>
        </div>
      </div>

      {/* Center Status */}
      <div className="font-mono text-white/45 text-[10px] tracking-[0.2em] hidden md:block">
        COMMAND CENTER / SESSION 0042
      </div>

      {/* Right Controls */}
      <div className="font-mono text-white/60 text-[10px] tracking-[0.16em] flex justify-end items-center gap-6 min-w-[280px]">
        <button className="transition-colors flex items-center gap-2 hover:text-white">
          <Command className="size-3.5" />
          <span> K</span>
        </button>
        
        <button 
          onClick={onToggleRecording}
          className={`transition-colors flex items-center gap-2 ${
            isRecording ? 'text-[#EA4C02] animate-pulse' : 'hover:text-white'
          }`}
        >
          <Mic className="size-3.5" />
          <span>{isRecording ? 'RECORDING' : 'VOICE'}</span>
        </button>

        <div className="flex items-center gap-2">
          <span className="shadow-[0px_0px_10px_rgba(74,_222,_128,_0.8)] rounded-full bg-emerald-400 size-1.5" />
          <span>CORE ONLINE</span>
        </div>

        <div className="rounded-full text-white/80 border border-white/25 flex justify-center items-center size-8 font-mono text-xs">
          T
        </div>
      </div>
    </header>
  );
};