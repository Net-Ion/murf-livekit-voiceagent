'use client';

import React from 'react';
import { Button } from '@/components/ui/button';
import {
  ShieldCheck,
  Wallet,
  MessageSquare,
  Database,
  Landmark,
  Mic,
  Play,
  ArrowRight,
  Lock,
  Cpu,
  Zap,
  Volume2,
  CheckCircle2,
  Sparkles,
  BarChart2,
} from 'lucide-react';
import { FintechCharacterIllustration } from './fintech-character-illustration';
import { ThemeToggle } from './theme-toggle';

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
      className="min-h-screen w-full bg-slate-50 dark:bg-[#050816] text-slate-900 dark:text-white flex flex-col selection:bg-blue-600 selection:text-white relative overflow-x-hidden transition-colors duration-300"
    >
      {/* Background Texture & Glow Blobs */}
      <div className="fixed inset-0 pointer-events-none z-0">
        <div className="absolute top-0 left-1/4 size-[500px] bg-blue-600/10 dark:bg-blue-600/10 rounded-full blur-[140px]" />
        <div className="absolute top-1/3 right-10 size-[450px] bg-cyan-500/10 dark:bg-cyan-500/10 rounded-full blur-[120px]" />
        <div className="absolute bottom-10 left-10 size-[500px] bg-indigo-600/10 dark:bg-indigo-600/10 rounded-full blur-[160px]" />
        {/* Subtle grid pattern */}
        <div
          className="absolute inset-0 opacity-[0.03] dark:opacity-[0.03]"
          style={{
            backgroundImage: `radial-gradient(rgba(59, 130, 246, 0.4) 1px, transparent 1px)`,
            backgroundSize: '24px 24px',
          }}
        />
      </div>

      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-50 w-full bg-white/80 dark:bg-[#050816]/80 backdrop-blur-xl border-b border-slate-200/80 dark:border-blue-900/30 px-6 lg:px-16 py-4 flex items-center justify-between transition-all duration-300">
        <div className="flex items-center gap-3">
          <div className="bg-gradient-to-tr from-blue-600 to-cyan-400 p-2.5 rounded-2xl shadow-lg shadow-blue-500/20 text-white">
            <Landmark className="size-6" />
          </div>
          <div>
            <div className="font-extrabold text-lg tracking-tight text-slate-900 dark:text-white flex items-center gap-2">
              Bharat Finance Saathi
              <span className="text-[10px] bg-blue-500/10 dark:bg-blue-500/20 text-blue-700 dark:text-blue-300 border border-blue-400/30 px-2 py-0.5 rounded-full font-bold">
                PRO AI
              </span>
            </div>
            <div className="text-xs font-semibold text-blue-600 dark:text-cyan-400">भारत फाइनेंस साथी</div>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600 dark:text-slate-300">
          <a href="#home" className="hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
            Home
          </a>
          <a href="#voice-ai" className="hover:text-blue-600 dark:hover:text-blue-400 transition-colors flex items-center gap-1.5">
            Voice AI <span className="size-2 rounded-full bg-cyan-500 dark:bg-cyan-400 animate-pulse" />
          </a>
          <a href="#features" className="hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
            Features
          </a>
          <a href="#security" className="hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
            Security
          </a>
          <a
            href="/analytics"
            className="text-blue-700 dark:text-cyan-300 font-semibold hover:text-blue-800 dark:hover:text-cyan-200 transition-colors flex items-center gap-1 bg-blue-50 dark:bg-cyan-500/10 border border-blue-200 dark:border-cyan-400/20 px-3 py-1 rounded-full text-xs"
          >
            <BarChart2 className="size-3.5" />
            Analytics
          </a>
        </nav>

        {/* Right Header Controls: Theme Toggle & Get Started */}
        <div className="flex items-center gap-3">
          <ThemeToggle showLabel />
          <Button
            onClick={onStartCall}
            className="rounded-full font-bold text-xs uppercase tracking-wider bg-gradient-to-r from-blue-600 via-blue-500 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white shadow-lg shadow-blue-500/20 hover:-translate-y-0.5 transition-all duration-300 px-6 py-5 cursor-pointer"
          >
            <Mic className="size-4 mr-1.5 animate-pulse" />
            Get Started
          </Button>
        </div>
      </header>

      {/* Main Container */}
      <main className="relative z-10 flex-1 w-full max-w-7xl mx-auto px-6 lg:px-12 py-8 lg:py-16 flex flex-col gap-24">
        {/* HERO SECTION */}
        <section id="home" className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-8 items-center pt-4">
          {/* Left Column: 3D Fintech AI Character Illustration */}
          <div className="lg:col-span-6 flex justify-center order-2 lg:order-1 relative">
            <FintechCharacterIllustration />
          </div>

          {/* Right Column: Hero Content */}
          <div className="lg:col-span-6 flex flex-col items-start text-left order-1 lg:order-2">
            {/* Floating Glass Memory Badge */}
            <div className="inline-flex items-center gap-2.5 bg-white/90 dark:bg-[#0B1020]/90 border border-emerald-500/40 dark:border-emerald-500/30 backdrop-blur-xl px-4 py-2 rounded-full text-xs font-bold text-emerald-800 dark:text-emerald-300 mb-6 shadow-md shadow-emerald-500/10">
              <Database className="size-4 text-emerald-600 dark:text-emerald-400" />
              <span className="size-2 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse" />
              Memory Enabled • Automatic Profile Context
            </div>

            {/* Main Headline */}
            <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold text-slate-900 dark:text-white tracking-tight leading-[1.15] mb-4">
              Your AI Financial{' '}
              <span className="bg-gradient-to-r from-blue-600 via-blue-500 to-cyan-500 dark:from-blue-400 dark:via-cyan-300 dark:to-sky-400 bg-clip-text text-transparent drop-shadow-xs dark:drop-shadow-[0_0_25px_rgba(56,189,248,0.3)]">
                Saathi for Bharat
              </span>
            </h1>

            {/* Hindi Subtitle */}
            <h2 className="text-xl md:text-2xl font-bold text-blue-700 dark:text-cyan-300 mb-6 font-sans flex items-center gap-2">
              <span>स्मार्ट बचत, सुरक्षित बैंकिंग और बेहतर वित्तीय निर्णय</span>
            </h2>

            {/* Description */}
            <p className="text-slate-600 dark:text-slate-300 text-base md:text-lg leading-relaxed mb-8 max-w-xl font-normal">
              Empowering millions across India with real-time spoken guidance in{' '}
              <strong className="text-slate-900 dark:text-white font-semibold">Hindi & English</strong>. Get instant eligibility checks for{' '}
              <strong className="text-blue-700 dark:text-blue-300 font-semibold">PMMY Mudra Loans</strong>, expert advice on{' '}
              <strong className="text-emerald-700 dark:text-emerald-300 font-semibold">UPI/OTP fraud safety</strong>, and smart saving strategies.
            </p>

            {/* Action CTA Buttons */}
            <div className="flex flex-wrap items-center gap-4 w-full sm:w-auto">
              <Button
                size="lg"
                onClick={onStartCall}
                className="w-full sm:w-auto rounded-full font-bold text-sm tracking-wider uppercase bg-gradient-to-r from-blue-600 via-blue-500 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white shadow-xl shadow-blue-600/35 hover:shadow-blue-500/50 hover:-translate-y-1 transition-all duration-300 py-6 px-8 flex items-center justify-center gap-2 cursor-pointer"
              >
                <Mic className="size-5 text-cyan-200 animate-pulse" />
                {startButtonText || 'Start Talking'}
                <ArrowRight className="size-4 ml-1" />
              </Button>

              <a
                href="#voice-ai"
                className="w-full sm:w-auto rounded-full font-bold text-sm tracking-wider uppercase bg-white hover:bg-blue-50/80 dark:bg-[#0B1020]/80 dark:hover:bg-blue-950/60 border border-slate-200 dark:border-blue-500/30 text-blue-700 dark:text-blue-200 hover:text-blue-900 dark:hover:text-white backdrop-blur-xl shadow-xs hover:shadow-md hover:-translate-y-0.5 transition-all duration-300 py-3.5 px-6 flex items-center justify-center gap-2 text-center"
              >
                <Play className="size-4 text-blue-600 dark:text-cyan-400 fill-blue-600/20 dark:fill-cyan-400/20" />
                Watch Voice Demo
              </a>
            </div>

            {/* Key Value Points */}
            <div className="mt-8 pt-6 border-t border-slate-200 dark:border-blue-900/30 grid grid-cols-3 gap-4 text-xs font-semibold text-slate-600 dark:text-slate-400">
              <div className="flex items-center gap-1.5">
                <CheckCircle2 className="size-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
                <span>Zero Banking Credentials</span>
              </div>
              <div className="flex items-center gap-1.5">
                <CheckCircle2 className="size-4 text-blue-600 dark:text-blue-400 shrink-0" />
                <span>Mudra Loan Checker</span>
              </div>
              <div className="flex items-center gap-1.5">
                <CheckCircle2 className="size-4 text-cyan-600 dark:text-cyan-400 shrink-0" />
                <span>Persistent Memory</span>
              </div>
            </div>
          </div>
        </section>

        {/* VOICE / SOUND ANIMATION AREA SECTION */}
        <section id="voice-ai" className="w-full relative">
          <div className="bg-white dark:bg-gradient-to-br dark:from-[#0B1020]/90 dark:via-[#10182B]/80 dark:to-[#050816]/90 border border-slate-200 dark:border-blue-500/20 backdrop-blur-2xl rounded-3xl p-8 md:p-12 shadow-xl dark:shadow-2xl shadow-blue-500/5 dark:shadow-blue-500/10 relative overflow-hidden">
            {/* Background Glow Ring */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 size-96 bg-blue-500/10 dark:bg-blue-500/10 rounded-full blur-3xl pointer-events-none" />

            <div className="relative z-10 flex flex-col items-center text-center">
              {/* Voice AI Header */}
              <div className="inline-flex items-center gap-2 bg-blue-50 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-400/20 px-3.5 py-1.5 rounded-full text-xs font-bold text-blue-700 dark:text-blue-300 mb-4">
                <Sparkles className="size-3.5 text-blue-600 dark:text-cyan-400" />
                LIVE SOUND VISUALIZER & VOICE INTERACTION
              </div>

              <h2 className="text-2xl md:text-3xl font-extrabold text-slate-900 dark:text-white mb-2">
                Talk Directly with Your Voice Assistant
              </h2>
              <p className="text-slate-600 dark:text-slate-400 text-sm max-w-xl mb-8 font-medium">
                Experience ultra-low latency voice responses in native Hindi or natural English. Tap the microphone below to launch your voice session.
              </p>

              {/* Sound Animation Preview & Mic Trigger */}
              <div className="relative flex flex-col items-center justify-center my-4">
                {/* Concentric Pulse Waves */}
                <div className="absolute size-48 md:size-56 rounded-full border border-blue-500/20 animate-[ping_3s_cubic-bezier(0,0,0.2,1)_infinite]" />
                <div className="absolute size-60 md:size-68 rounded-full border border-cyan-400/15 animate-[ping_4s_cubic-bezier(0,0,0.2,1)_infinite_1s]" />

                {/* Central Interactive Voice Visualizer Orb */}
                <button
                  onClick={onStartCall}
                  className="relative z-20 size-32 md:size-40 rounded-full bg-gradient-to-tr from-blue-600 via-indigo-600 to-cyan-400 p-[3px] shadow-[0_0_50px_rgba(37,99,235,0.4)] hover:shadow-[0_0_70px_rgba(56,189,248,0.6)] transition-all duration-500 transform hover:scale-105 active:scale-95 group cursor-pointer"
                >
                  <div className="size-full rounded-full bg-slate-50 dark:bg-[#050816] backdrop-blur-xl flex flex-col items-center justify-center text-slate-900 dark:text-white relative overflow-hidden">
                    <div className="absolute inset-0 bg-blue-600/10 group-hover:bg-blue-600/20 transition-colors" />
                    <Mic className="size-10 text-blue-600 dark:text-cyan-300 group-hover:text-blue-700 dark:group-hover:text-white transition-colors animate-pulse mb-1" />
                    <span className="text-[11px] font-extrabold text-blue-700 dark:text-blue-200 tracking-wider uppercase">
                      TAP TO TALK
                    </span>
                  </div>
                </button>
              </div>

              {/* Frequency Bar Waves Illustration */}
              <div className="flex items-center gap-1.5 mt-8 h-8">
                {[40, 70, 30, 90, 50, 80, 100, 65, 45, 85, 35, 95, 60, 40].map((h, idx) => (
                  <div
                    key={idx}
                    className="w-1.5 bg-gradient-to-t from-blue-600 to-cyan-400 rounded-full animate-pulse"
                    style={{
                      height: `${h}%`,
                      animationDelay: `${(idx % 5) * 0.15}s`,
                    }}
                  />
                ))}
              </div>

              <div className="mt-4 text-xs font-semibold text-slate-600 dark:text-slate-400 flex items-center gap-2">
                <span className="size-2 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse" />
                Speech Recognition Ready • Spoken Response (Anisha Voice)
              </div>
            </div>
          </div>
        </section>

        {/* FEATURES SECTION */}
        <section id="features" className="w-full flex flex-col gap-10">
          <div className="text-center max-w-2xl mx-auto">
            <div className="inline-flex items-center gap-2 bg-blue-50 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-400/20 px-3.5 py-1.5 rounded-full text-xs font-bold text-blue-700 dark:text-cyan-300 mb-3">
              <Zap className="size-3.5" />
              INTELLIGENT FINANCIAL SUITE
            </div>
            <h2 className="text-3xl md:text-4xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              Designed for Everyday Bharat
            </h2>
            <p className="text-slate-600 dark:text-slate-400 text-sm md:text-base mt-2 font-medium">
              Powerful voice AI tools built to simplify banking, scheme guidance, and digital security.
            </p>
          </div>

          {/* 4 Premium Cards Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {/* Card 1: Bilingual Voice Support */}
            <div className="bg-white dark:bg-[#0B1020]/80 border border-slate-200 dark:border-blue-500/20 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-blue-500/5 hover:border-blue-400/60 dark:hover:border-blue-500/40 hover:-translate-y-1 transition-all duration-300 flex flex-col justify-between group">
              <div>
                <div className="size-12 rounded-2xl bg-blue-100 dark:bg-blue-600/20 border border-blue-200 dark:border-blue-500/30 flex items-center justify-center text-blue-600 dark:text-blue-400 mb-5 group-hover:scale-110 transition-transform">
                  <MessageSquare className="size-6" />
                </div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-2">Bilingual Voice Support</h3>
                <p className="text-slate-600 dark:text-slate-300 text-xs leading-relaxed font-normal">
                  Speak naturally in Hindi (native Devanagari) or English. Saathi auto-detects your language and responds seamlessly.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-100 dark:border-blue-900/30 text-[11px] font-bold text-blue-600 dark:text-cyan-400 flex items-center justify-between">
                <span>Hindi & English</span>
                <Volume2 className="size-4" />
              </div>
            </div>

            {/* Card 2: UPI & OTP Protection */}
            <div className="bg-white dark:bg-[#0B1020]/80 border border-slate-200 dark:border-emerald-500/20 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-emerald-500/5 hover:border-emerald-400/60 dark:hover:border-emerald-500/40 hover:-translate-y-1 transition-all duration-300 flex flex-col justify-between group">
              <div>
                <div className="size-12 rounded-2xl bg-emerald-100 dark:bg-emerald-600/20 border border-emerald-200 dark:border-emerald-500/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mb-5 group-hover:scale-110 transition-transform">
                  <ShieldCheck className="size-6" />
                </div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-2">UPI & Fraud Protection</h3>
                <p className="text-slate-600 dark:text-slate-300 text-xs leading-relaxed font-normal">
                  Learn how to identify fake QR codes, avoid phishing links, and protect your hard-earned money from digital scams.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-100 dark:border-emerald-900/30 text-[11px] font-bold text-emerald-700 dark:text-emerald-300 flex items-center justify-between">
                <span>100% Scam Awareness</span>
                <Lock className="size-4" />
              </div>
            </div>

            {/* Card 3: Smart Savings & Budgeting */}
            <div className="bg-white dark:bg-[#0B1020]/80 border border-slate-200 dark:border-amber-500/20 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-amber-500/5 hover:border-amber-400/60 dark:hover:border-amber-500/40 hover:-translate-y-1 transition-all duration-300 flex flex-col justify-between group">
              <div>
                <div className="size-12 rounded-2xl bg-amber-100 dark:bg-amber-600/20 border border-amber-200 dark:border-amber-500/30 flex items-center justify-center text-amber-600 dark:text-amber-400 mb-5 group-hover:scale-110 transition-transform">
                  <Landmark className="size-6" />
                </div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-2">Mudra Scheme Eligibility</h3>
                <p className="text-slate-600 dark:text-slate-300 text-xs leading-relaxed font-normal">
                  Instantly verify eligibility for Pradhan Mantri Mudra Yojana (Shishu, Kishor, Tarun up to ₹10 Lakhs) with local rules.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-100 dark:border-amber-900/30 text-[11px] font-bold text-amber-700 dark:text-amber-300 flex items-center justify-between">
                <span>PMMY Rule Engine</span>
                <Wallet className="size-4" />
              </div>
            </div>

            {/* Card 4: Real-Time Financial Guidance */}
            <div className="bg-white dark:bg-[#0B1020]/80 border border-slate-200 dark:border-indigo-500/20 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-indigo-500/5 hover:border-indigo-400/60 dark:hover:border-indigo-500/40 hover:-translate-y-1 transition-all duration-300 flex flex-col justify-between group">
              <div>
                <div className="size-12 rounded-2xl bg-indigo-100 dark:bg-indigo-600/20 border border-indigo-200 dark:border-indigo-500/30 flex items-center justify-center text-indigo-600 dark:text-indigo-400 mb-5 group-hover:scale-110 transition-transform">
                  <Cpu className="size-6" />
                </div>
                <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-2">Persistent Memory</h3>
                <p className="text-slate-600 dark:text-slate-300 text-xs leading-relaxed font-normal">
                  Saathi safely remembers user profiles with explicit consent, eliminating repetitive details across future voice calls.
                </p>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-100 dark:border-indigo-900/30 text-[11px] font-bold text-indigo-700 dark:text-indigo-300 flex items-center justify-between">
                <span>SQLite Memory</span>
                <Database className="size-4" />
              </div>
            </div>
          </div>
        </section>

        {/* SECURITY SECTION */}
        <section id="security" className="w-full">
          <div className="bg-gradient-to-r from-white via-blue-50/50 to-white dark:from-[#0B1020] dark:via-[#10182B] dark:to-[#0B1020] border border-slate-200 dark:border-blue-500/25 backdrop-blur-2xl rounded-3xl p-8 md:p-12 shadow-xl flex flex-col md:flex-row items-center justify-between gap-8 relative overflow-hidden">
            <div className="absolute top-0 right-0 size-64 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none" />

            <div className="flex items-start gap-6 relative z-10">
              <div className="p-4 rounded-2xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-400/30 text-emerald-600 dark:text-emerald-400 shrink-0">
                <ShieldCheck className="size-10" />
              </div>
              <div>
                <div className="inline-flex items-center gap-2 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-500/20 px-3 py-1 rounded-full text-xs font-bold mb-3">
                  BANK-GRADE SAFETY GUARANTEE
                </div>
                <h2 className="text-2xl md:text-3xl font-extrabold text-slate-900 dark:text-white mb-2">
                  100% Confidential & Secure Guidance
                </h2>
                <p className="text-slate-600 dark:text-slate-300 text-sm max-w-2xl leading-relaxed font-medium">
                  Bharat Finance Saathi is built for educational & advisory assistance only.{' '}
                  <span className="text-emerald-700 dark:text-emerald-300 font-bold">
                    We will NEVER ask for or store your PIN, OTP, password, or banking credentials.
                  </span>
                </p>
              </div>
            </div>

            <div className="relative z-10 shrink-0">
              <Button
                onClick={onStartCall}
                className="rounded-full font-bold text-xs uppercase tracking-wider bg-emerald-600 hover:bg-emerald-500 text-white px-6 py-5 shadow-lg shadow-emerald-600/30 cursor-pointer"
              >
                Talk Safely Now
              </Button>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="w-full bg-white dark:bg-[#03050d] border-t border-slate-200 dark:border-blue-900/30 py-8 px-6 lg:px-16 text-center text-xs text-slate-600 dark:text-slate-400 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-2">
          <Landmark className="size-4 text-blue-600 dark:text-blue-400" />
          <span className="font-bold text-slate-900 dark:text-white">Bharat Finance Saathi</span>
          <span>© 2026. All rights reserved.</span>
        </div>
        <div className="flex items-center gap-6 text-slate-600 dark:text-slate-400">
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse" />
            System Operational
          </span>
          <a href="#features" className="hover:text-slate-900 dark:hover:text-white transition-colors">
            Features
          </a>
          <a href="#security" className="hover:text-slate-900 dark:hover:text-white transition-colors">
            Security
          </a>
        </div>
      </footer>
    </div>
  );
};
