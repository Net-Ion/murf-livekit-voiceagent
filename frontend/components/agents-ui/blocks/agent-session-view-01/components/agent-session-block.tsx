'use client';

import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, type MotionProps, motion } from 'motion/react';
import {
  useAgent,
  useSessionContext,
  useSessionMessages,
  useChat,
  useTrackToggle,
  useVoiceAssistant,
} from '@livekit/components-react';
import { Track } from 'livekit-client';
import { AgentChatTranscript } from '@/components/agents-ui/agent-chat-transcript';
import {
  AgentControlBar,
  type AgentControlBarControls,
} from '@/components/agents-ui/agent-control-bar';
import { cn } from '@/lib/shadcn/utils';
import { Mic, MicOff, ShieldCheck, Sparkles, MessageSquare, Landmark, Wallet, Database, FileText } from 'lucide-react';
import { toast } from 'sonner';
import { MudraEligibilityCard, type MudraEligibilityData } from '@/components/app/mudra-eligibility-card';
import { ThemeToggle } from '@/components/app/theme-toggle';

const CHAT_MOTION_PROPS: MotionProps = {
  variants: {
    hidden: {
      opacity: 0,
      transition: {
        ease: 'easeOut',
        duration: 0.3,
      },
    },
    visible: {
      opacity: 1,
      transition: {
        delay: 0.2,
        ease: 'easeOut',
        duration: 0.3,
      },
    },
  },
  initial: 'hidden',
  animate: 'visible',
  exit: 'hidden',
};

export interface AgentSessionView_01Props {
  preConnectMessage?: string;
  supportsChatInput?: boolean;
  supportsVideoInput?: boolean;
  supportsScreenShare?: boolean;
  isPreConnectBufferEnabled?: boolean;
  audioVisualizerType?: 'bar' | 'wave' | 'grid' | 'radial' | 'aura';
  audioVisualizerColor?: `#${string}`;
  audioVisualizerColorShift?: number;
  audioVisualizerBarCount?: number;
  audioVisualizerGridRowCount?: number;
  audioVisualizerGridColumnCount?: number;
  audioVisualizerRadialBarCount?: number;
  audioVisualizerRadialRadius?: number;
  audioVisualizerWaveLineWidth?: number;
  className?: string;
}

export function AgentSessionView_01({
  preConnectMessage = 'Agent is listening, ask it a question',
  supportsChatInput = true,
  supportsVideoInput = true,
  supportsScreenShare = true,
  isPreConnectBufferEnabled = true,
  audioVisualizerType,
  audioVisualizerColor,
  audioVisualizerColorShift,
  audioVisualizerBarCount,
  audioVisualizerGridRowCount,
  audioVisualizerGridColumnCount,
  audioVisualizerRadialBarCount,
  audioVisualizerRadialRadius,
  audioVisualizerWaveLineWidth,
  ref,
  className,
  ...props
}: React.ComponentProps<'section'> & AgentSessionView_01Props) {
  const session = useSessionContext();
  const { messages } = useSessionMessages(session);
  const [chatOpen, setChatOpen] = useState(false);
  const [showEligibilityCard, setShowEligibilityCard] = useState(false);
  const [mudraData, setMudraData] = useState<MudraEligibilityData | undefined>({
    scheme: 'Pradhan Mantri Mudra Yojana (PMMY)',
    scheme_hindi: 'प्रधानमंत्री मुद्रा योजना',
    category: 'Shishu',
    eligibility_status: 'Eligible',
    max_loan_limit: 50000,
    requested_amount: 40000,
    business_type: 'Tailoring Shop',
    reason: 'Applicant qualifies for Mudra loan under the Shishu category up to Rs 50,000.',
    document_checklist: [
      'Aadhaar Card / Voter ID (Proof of Identity)',
      'PAN Card (or Form 60)',
      'Proof of Residence (Utility Bill)',
      '2 Recent Passport Photographs',
      'Quotation / Invoice for Machinery or Stock',
    ],
    data_source: 'Local Mudra Rule Engine v1.0',
    checked_at: new Date().toISOString(),
  });
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const { state: agentState } = useAgent();
  const { send } = useChat();

  const {
    enabled: isMicEnabled,
    toggle: toggleMic,
    pending: isMicPending,
  } = useTrackToggle({
    source: Track.Source.Microphone,
  });

  const controls: AgentControlBarControls = {
    leave: true,
    microphone: true,
    chat: supportsChatInput,
    camera: supportsVideoInput,
    screenShare: supportsScreenShare,
  };

  useEffect(() => {
    const lastMessage = messages.at(-1);
    const lastMessageIsLocal = lastMessage?.from?.isLocal === true;

    if (scrollAreaRef.current && lastMessageIsLocal) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }

    // Auto-detect mudra queries in agent response
    if (lastMessage?.message && lastMessage.message.toLowerCase().includes('mudra')) {
      setShowEligibilityCard(true);
    }
  }, [messages]);

  const suggestions = [
    {
      label: 'Mudra Scheme',
      hindi: 'मुद्रा योजना पात्रता',
      query: 'Check my Mudra loan eligibility for a tailoring shop of Rs 40,000.',
      icon: <Landmark className="size-4 text-blue-600 dark:text-blue-400" />,
    },
    {
      label: 'Kishor Docs',
      hindi: 'किशोर लोन दस्तावेज़',
      query: 'What documents are required for Kishor Mudra loan category?',
      icon: <FileText className="size-4 text-sky-600 dark:text-sky-400" />,
    },
    {
      label: 'UPI Safety',
      hindi: 'UPI सुरक्षा',
      query: 'Tell me about UPI safety guidelines and OTP scams.',
      icon: <ShieldCheck className="size-4 text-emerald-600 dark:text-emerald-400" />,
    },
    {
      label: 'Save Money',
      hindi: 'पैसे बचाएं',
      query: 'Give me practical tips to save money daily.',
      icon: <Wallet className="size-4 text-amber-600 dark:text-amber-400" />,
    },
  ];

  const handleSuggestionClick = async (query: string) => {
    try {
      if (!isMicEnabled && typeof toggleMic === 'function') {
        if (
          typeof navigator !== 'undefined' &&
          navigator.mediaDevices &&
          typeof navigator.mediaDevices.getUserMedia === 'function'
        ) {
          await toggleMic(true);
        }
      }
      if (query.toLowerCase().includes('mudra')) {
        setShowEligibilityCard(true);
        fetch('/api/mudra-eligibility', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            age: 25,
            has_business: true,
            business_type: 'Tailoring Shop',
            needs_loan_amount: 40000,
          }),
        })
          .then((res) => res.json())
          .then((data) => setMudraData(data))
          .catch((err) => console.error(err));
      }
      await send(query);
      toast.success(`Asking: "${query.substring(0, 30)}..."`);
    } catch (err) {
      console.error('Failed to send suggestion:', err);
    }
  };

  return (
    <section
      ref={ref}
      className={cn(
        'bg-slate-50 dark:bg-[#050816] text-slate-900 dark:text-white relative z-10 h-full w-full overflow-hidden flex flex-col transition-colors duration-300',
        className
      )}
      {...props}
    >
      <style>{`
        @keyframes pulse-ring {
          0% { transform: scale(0.95); opacity: 0.8; }
          50% { transform: scale(1.1); opacity: 0.4; }
          100% { transform: scale(1.3); opacity: 0; }
        }
        @keyframes spin-slow {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        .ripple-animate {
          animation: pulse-ring 2s cubic-bezier(0.215, 0.610, 0.355, 1) infinite;
        }
        .ripple-animate-fast {
          animation: pulse-ring 1.2s cubic-bezier(0.215, 0.610, 0.355, 1) infinite;
        }
        .spin-slow {
          animation: spin-slow 12s linear infinite;
        }
      `}</style>

      {/* Premium Header */}
      <header className="w-full h-16 flex items-center justify-between px-6 md:px-12 border-b border-slate-200/80 dark:border-blue-900/30 bg-white/80 dark:bg-[#0B1020]/80 backdrop-blur-xl z-30 shrink-0">
        <div className="flex items-center gap-3">
          <div className="bg-blue-600 text-white p-2 rounded-xl shadow-md shadow-blue-500/10">
            <Landmark className="size-5" />
          </div>
          <div>
            <h2 className="font-extrabold text-base text-slate-900 dark:text-blue-50 leading-none">
              Bharat Finance Saathi
            </h2>
            <span className="text-[10px] text-blue-600 dark:text-blue-400 font-bold tracking-wider uppercase">
              भारत फाइनेंस साथी
            </span>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <ThemeToggle showLabel />
          <div className="hidden sm:flex items-center gap-1.5 bg-emerald-100/80 dark:bg-emerald-950/40 border border-emerald-300/40 dark:border-emerald-200/40 px-3 py-1 rounded-full text-xs font-bold text-emerald-800 dark:text-emerald-300 shadow-xs">
            <Database className="size-3 text-emerald-600 dark:text-emerald-400" />
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            Memory enabled
          </div>
          <div className="flex items-center gap-2 bg-blue-100/80 dark:bg-blue-950/40 border border-blue-200/40 dark:border-blue-200/20 px-3 py-1 rounded-full text-xs font-bold text-blue-800 dark:text-blue-300 shadow-xs">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
            Hindi & English
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="flex-1 w-full relative min-h-0 flex flex-col justify-center">
        <AnimatePresence mode="wait">
          {!chatOpen ? (
            <motion.div
              key="center-mic-view"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.3 }}
              className="flex-1 flex flex-col items-center justify-center p-6 pb-20"
            >
              {/* Concentric pulsing circles for glowing animation */}
              {isMicEnabled && agentState === 'listening' && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div className="absolute size-64 rounded-full border border-blue-400/20 ripple-animate" />
                  <div
                    className="absolute size-80 rounded-full border border-sky-400/15 ripple-animate-fast"
                    style={{ animationDelay: '0.4s' }}
                  />
                  <div
                    className="absolute size-96 rounded-full border border-blue-300/5 ripple-animate"
                    style={{ animationDelay: '0.8s' }}
                  />
                </div>
              )}
              {isMicEnabled && agentState === 'speaking' && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div className="absolute size-64 rounded-full border-2 border-blue-500/20 ripple-animate-fast" />
                  <div
                    className="absolute size-80 rounded-full border border-blue-400/15 ripple-animate"
                    style={{ animationDelay: '0.3s' }}
                  />
                  <div
                    className="absolute size-96 rounded-full border border-sky-300/5 ripple-animate-fast"
                    style={{ animationDelay: '0.6s' }}
                  />
                </div>
              )}
              {isMicEnabled && agentState === 'thinking' && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div className="absolute size-64 rounded-full border border-dashed border-sky-500/30 spin-slow" />
                  <div className="absolute size-72 rounded-full border border-dotted border-blue-400/10 animate-pulse" />
                </div>
              )}

              {/* Central Microphone Button */}
              <button
                onClick={async () => {
                  if (
                    typeof navigator !== 'undefined' &&
                    navigator.mediaDevices &&
                    typeof navigator.mediaDevices.getUserMedia === 'function'
                  ) {
                    await toggleMic();
                  }
                }}
                disabled={isMicPending}
                className={cn(
                  'relative z-20 size-36 md:size-44 rounded-full flex flex-col items-center justify-center transition-all duration-500 shadow-2xl focus:outline-none cursor-pointer transform hover:scale-105 active:scale-95',
                  isMicEnabled
                    ? 'bg-gradient-to-tr from-blue-600 via-blue-600 to-sky-500 text-white shadow-blue-600/30 hover:shadow-blue-600/50 ring-8 ring-blue-500/10'
                    : 'bg-white dark:bg-slate-800 border border-blue-100 dark:border-slate-700 text-slate-400 hover:text-slate-500 shadow-md'
                )}
              >
                {isMicEnabled ? (
                  <Mic className="size-16 text-white animate-pulse" />
                ) : (
                  <MicOff className="size-16 text-slate-400 dark:text-slate-500" />
                )}
              </button>

              {/* Status Indicator */}
              <div className="mt-8 text-center z-20">
                <p
                  className={cn(
                    'text-sm font-extrabold tracking-wider uppercase transition-colors duration-305',
                    !isMicEnabled
                      ? 'text-slate-500 dark:text-slate-400'
                      : agentState === 'listening'
                        ? 'text-blue-600 dark:text-blue-400 animate-pulse'
                        : agentState === 'speaking'
                          ? 'text-emerald-600 dark:text-emerald-400'
                          : agentState === 'thinking'
                            ? 'text-sky-600 dark:text-sky-400'
                            : 'text-blue-800/80 dark:text-blue-300/80'
                  )}
                >
                  {!isMicEnabled
                    ? 'Microphone Muted'
                    : agentState === 'listening'
                      ? 'Listening / बोलिए'
                      : agentState === 'speaking'
                        ? 'Speaking / सुनिए'
                        : agentState === 'thinking'
                          ? 'Thinking / सोच रहा हूँ'
                          : 'Connected / जुड़े हुए हैं'}
                </p>
                <p className="text-xs text-blue-900/60 dark:text-blue-300/60 mt-2 max-w-xs font-semibold leading-relaxed">
                  {!isMicEnabled
                    ? 'Tap the button above to unmute'
                    : agentState === 'listening'
                      ? 'Ask me anything in Hindi or English.'
                      : agentState === 'speaking'
                        ? 'Bharat Finance Saathi is responding.'
                        : agentState === 'thinking'
                          ? 'Processing your financial query...'
                          : 'Speak now or click a suggestion below.'}
                </p>
              </div>

              {/* Mudra Eligibility Status Card */}
              {showEligibilityCard && (
                <div className="mt-6 w-full max-w-lg z-30 px-4 animate-fade-in">
                  <MudraEligibilityCard data={mudraData} />
                </div>
              )}

              {/* Quick Suggestion Chips */}
              <div className="mt-8 w-full max-w-lg z-20">
                <p className="text-center text-[10px] font-extrabold text-blue-900/40 dark:text-blue-300/40 mb-4 tracking-widest uppercase">
                  Quick Suggestions / त्वरित सुझाव
                </p>
                <div className="grid grid-cols-2 gap-3 px-4">
                  {suggestions.map((s) => (
                    <button
                      key={s.label}
                      onClick={() => handleSuggestionClick(s.query)}
                      className="flex items-center gap-3 bg-white/70 dark:bg-slate-800/70 hover:bg-blue-50/50 dark:hover:bg-blue-950/40 border border-blue-100/50 dark:border-blue-900/30 rounded-2xl p-3 text-left transition-all duration-300 transform hover:scale-[1.02] active:scale-95 shadow-xs hover:shadow-md cursor-pointer group"
                    >
                      <div className="bg-blue-50 dark:bg-blue-950 text-blue-600 dark:text-blue-400 group-hover:bg-blue-600 group-hover:text-white p-2.5 rounded-xl transition-colors duration-300 shadow-xs shrink-0">
                        {s.icon}
                      </div>
                      <div className="min-w-0">
                        <div className="font-extrabold text-xs text-blue-950 dark:text-blue-100 truncate">
                          {s.label}
                        </div>
                        <div className="text-[10px] text-blue-700/60 dark:text-blue-300/60 font-bold truncate mt-0.5">
                          {s.hindi}
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </motion.div>
          ) : (
            <motion.div
              key="chat-transcript-view"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex-1 flex flex-col min-h-0 relative"
            >
              {/* Suggestion Chips as scrollable row at top of chat */}
              <div className="w-full border-b border-blue-100/20 dark:border-blue-900/20 bg-white/10 dark:bg-slate-900/10 backdrop-blur-xs py-3 px-4 flex gap-2 overflow-x-auto no-scrollbar scroll-smooth shrink-0 z-20">
                {suggestions.map((s) => (
                  <button
                    key={s.label}
                    onClick={() => handleSuggestionClick(s.query)}
                    className="flex-shrink-0 flex items-center gap-2 bg-white/80 dark:bg-slate-800/80 hover:bg-blue-50/80 dark:hover:bg-blue-950/60 border border-blue-100/50 dark:border-blue-900/30 rounded-full px-4 py-2 text-xs font-bold text-blue-950 dark:text-blue-50 transition-all cursor-pointer shadow-xs active:scale-95"
                  >
                    <span className="text-blue-600 dark:text-blue-400">{s.icon}</span>
                    <span>{s.label}</span>
                  </button>
                ))}
              </div>

              {/* Mudra Eligibility Status Card in Chat */}
              {showEligibilityCard && (
                <div className="w-full max-w-lg mx-auto p-4 z-20">
                  <MudraEligibilityCard data={mudraData} />
                </div>
              )}

              <div className="flex-1 overflow-y-auto w-full">
                <AgentChatTranscript
                  agentState={agentState}
                  messages={messages}
                  className="mx-auto w-full max-w-2xl [&_.is-user>div]:rounded-[22px] [&>div>div]:px-4 [&>div>div]:pt-6 md:[&>div>div]:px-6 pb-28"
                />
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Bottom Control Bar Area */}
      <div className="absolute inset-x-3 bottom-0 z-50 md:inset-x-12 max-w-2xl mx-auto w-full pb-4 md:pb-10 shrink-0">
        <div className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-xl border border-blue-100/40 dark:border-blue-900/20 p-3 rounded-[31px] shadow-2xl">
          <AgentControlBar
            variant="livekit"
            controls={controls}
            isChatOpen={chatOpen}
            isConnected={session.isConnected}
            onDisconnect={session.end}
            onIsChatOpenChange={setChatOpen}
            className="border-none shadow-none p-0 bg-transparent animate-fade-in"
          />
        </div>
      </div>
    </section>
  );
}
