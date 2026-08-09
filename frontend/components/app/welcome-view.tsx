'use client';

import React from 'react';
import { Button } from '@/components/ui/button';
import { ShieldCheck, Wallet, RefreshCw, MessageSquare, Database } from 'lucide-react';

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div
      ref={ref}
      className="min-h-screen w-full flex items-center justify-center p-4 bg-gradient-to-br from-blue-50 via-sky-50 to-white dark:from-slate-950 dark:via-blue-950/20 dark:to-slate-900"
    >
      <section className="relative z-10 w-full max-w-lg bg-white/70 dark:bg-slate-900/80 backdrop-blur-xl border border-blue-100/50 dark:border-blue-900/30 rounded-3xl p-8 md:p-10 shadow-2xl text-center flex flex-col items-center">
        {/* Decorative elements */}
        <div className="absolute -top-10 -left-10 w-40 h-40 bg-blue-400/20 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-10 -right-10 w-40 h-40 bg-sky-400/20 rounded-full blur-3xl pointer-events-none" />

        {/* Logo / Icon */}
        <div className="mb-6 flex items-center justify-center bg-blue-600 dark:bg-blue-500 text-white rounded-2xl p-4 shadow-lg shadow-blue-500/20 animate-pulse">
          <Wallet className="size-8" />
        </div>

        {/* Title & Branding */}
        <h1 className="text-3xl md:text-4xl font-extrabold text-blue-950 dark:text-blue-50 tracking-tight leading-tight">
          Bharat Finance Saathi
        </h1>
        <h2 className="text-xl md:text-2xl font-bold text-blue-600 dark:text-blue-400 mt-1 mb-3 font-sans">
          भारत फाइनेंस साथी
        </h2>
        <p className="text-blue-700/80 dark:text-blue-300/80 text-sm md:text-base max-w-md mb-4 leading-relaxed font-medium">
          Your personal multilingual AI assistant for smart saving, budgeting, and safe digital banking.
        </p>

        {/* Memory Enabled Status Indicator */}
        <div className="inline-flex items-center gap-2 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200/60 dark:border-emerald-800/40 px-3.5 py-1.5 rounded-full text-xs font-bold text-emerald-700 dark:text-emerald-300 mb-6 shadow-xs">
          <Database className="size-3.5 text-emerald-600 dark:text-emerald-400" />
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          Memory enabled
        </div>

        {/* Feature Grid */}
        <div className="w-full grid grid-cols-1 md:grid-cols-2 gap-4 mb-8 text-left">
          <div className="flex items-start gap-3 bg-white/60 dark:bg-slate-800/40 p-4 rounded-2xl border border-blue-50 dark:border-slate-800">
            <MessageSquare className="size-5 text-blue-600 dark:text-blue-400 mt-0.5 shrink-0" />
            <div>
              <h3 className="font-bold text-sm text-blue-950 dark:text-blue-100">Bilingual Support</h3>
              <p className="text-xs text-blue-800/70 dark:text-blue-300/70">Talk naturally in Hindi or English (Hinglish too!)</p>
            </div>
          </div>
          <div className="flex items-start gap-3 bg-white/60 dark:bg-slate-800/40 p-4 rounded-2xl border border-blue-50 dark:border-slate-800">
            <ShieldCheck className="size-5 text-emerald-600 dark:text-emerald-400 mt-0.5 shrink-0" />
            <div>
              <h3 className="font-bold text-sm text-blue-950 dark:text-blue-100">UPI & OTP Safety</h3>
              <p className="text-xs text-blue-800/70 dark:text-blue-300/70">Get expert advice on protecting your money from scams</p>
            </div>
          </div>
          <div className="flex items-start gap-3 bg-white/60 dark:bg-slate-800/40 p-4 rounded-2xl border border-blue-50 dark:border-slate-800">
            <Wallet className="size-5 text-blue-600 dark:text-blue-400 mt-0.5 shrink-0" />
            <div>
              <h3 className="font-bold text-sm text-blue-950 dark:text-blue-100">Smart Savings</h3>
              <p className="text-xs text-blue-800/70 dark:text-blue-300/70">Simple, practical budgeting advice and saving tips</p>
            </div>
          </div>
          <div className="flex items-start gap-3 bg-white/60 dark:bg-slate-800/40 p-4 rounded-2xl border border-blue-50 dark:border-slate-800">
            <RefreshCw className="size-5 text-blue-600 dark:text-blue-400 mt-0.5 shrink-0" />
            <div>
              <h3 className="font-bold text-sm text-blue-950 dark:text-blue-100">Real-Time Voice</h3>
              <p className="text-xs text-blue-800/70 dark:text-blue-300/70">Ultra-fast spoken responses with natural tone</p>
            </div>
          </div>
        </div>

        {/* Start Button */}
        <Button
          size="lg"
          onClick={onStartCall}
          className="w-full md:w-64 rounded-full font-bold text-sm tracking-wider uppercase bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-600/20 hover:shadow-blue-600/35 transition-all duration-300 transform hover:scale-105 active:scale-95 py-6"
        >
          {startButtonText}
        </Button>
      </section>

      {/* Safety Notice Footer */}
      <div className="fixed bottom-6 left-0 right-0 flex justify-center px-4 pointer-events-none">
        <div className="bg-white/40 dark:bg-slate-900/40 border border-blue-50 dark:border-slate-850 px-4 py-2 rounded-full text-xs text-blue-800/60 dark:text-blue-300/60 font-medium text-center">
          Saathi offers safe financial guidelines. We will never ask for PIN, OTP, or password.
        </div>
      </div>
    </div>
  );
};
