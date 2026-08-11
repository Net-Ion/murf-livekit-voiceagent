'use client';

import React from 'react';
import { ShieldCheck, Landmark, Mic, Database, Sparkles } from 'lucide-react';

export function FintechCharacterIllustration() {
  return (
    <div className="relative w-full max-w-lg aspect-square flex items-center justify-center mx-auto">
      {/* Background Radial Glows */}
      <div className="absolute inset-0 bg-gradient-to-tr from-blue-600/30 via-sky-500/20 to-indigo-600/30 rounded-full blur-3xl animate-pulse" />
      <div className="absolute size-72 bg-cyan-500/15 rounded-full blur-2xl top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />

      {/* Rotating Holographic Outer Ring */}
      <div className="absolute size-[80%] rounded-full border border-blue-500/20 border-dashed animate-[spin_25s_linear_infinite]" />
      <div className="absolute size-[68%] rounded-full border border-cyan-400/30 border-dotted animate-[spin_18s_linear_infinite_reverse]" />

      {/* Pulsing Concentric Aura Circles */}
      <div className="absolute size-[55%] rounded-full bg-blue-500/10 border border-blue-400/30 backdrop-blur-md shadow-[0_0_50px_rgba(37,99,235,0.2)] animate-pulse" />

      {/* Central 3D AI Sphere Core */}
      <div className="relative z-10 size-40 md:size-48 rounded-full bg-gradient-to-tr from-blue-700 via-indigo-600 to-sky-400 p-[2px] shadow-[0_0_60px_rgba(59,130,246,0.5)] flex items-center justify-center transform hover:scale-105 transition-transform duration-500">
        <div className="size-full rounded-full bg-[#0B1020]/90 backdrop-blur-xl flex flex-col items-center justify-center p-4 relative overflow-hidden group">
          {/* Inner Light Flare */}
          <div className="absolute -top-10 -left-10 size-24 bg-cyan-400/40 rounded-full blur-xl group-hover:scale-150 transition-transform duration-700" />
          
          {/* AI Sphere Core Graphic */}
          <div className="size-20 rounded-full bg-gradient-to-br from-blue-500 to-cyan-400 flex items-center justify-center text-white shadow-lg shadow-blue-500/40 animate-pulse mb-1">
            <Sparkles className="size-10 text-white animate-spin-slow" />
          </div>

          <span className="text-xs font-extrabold text-white tracking-widest uppercase">SAATHI AI</span>
          <span className="text-[10px] text-cyan-300 font-medium">भारत फाइनेंस साथी</span>
        </div>
      </div>

      {/* Floating 3D Financial Nodes around Character */}
      {/* Node 1: Rupee & Mudra Loan Node (Top Right) */}
      <div className="absolute top-6 right-6 z-20 flex items-center gap-2 bg-[#0B1020]/80 border border-blue-500/30 backdrop-blur-xl px-3.5 py-2 rounded-2xl shadow-xl shadow-blue-500/10 animate-[bounce_4s_infinite]">
        <div className="p-2 rounded-xl bg-blue-600/30 text-blue-400">
          <Landmark className="size-4" />
        </div>
        <div>
          <div className="text-[10px] text-slate-400 font-bold uppercase">Mudra Scheme</div>
          <div className="text-xs font-extrabold text-blue-200">Shishu • Kishor • Tarun</div>
        </div>
      </div>

      {/* Node 2: Security Shield (Bottom Left) */}
      <div className="absolute bottom-8 left-4 z-20 flex items-center gap-2 bg-[#0B1020]/80 border border-emerald-500/30 backdrop-blur-xl px-3.5 py-2 rounded-2xl shadow-xl shadow-emerald-500/10 animate-[bounce_5s_infinite_1s]">
        <div className="p-2 rounded-xl bg-emerald-600/30 text-emerald-400">
          <ShieldCheck className="size-4" />
        </div>
        <div>
          <div className="text-[10px] text-slate-400 font-bold uppercase">UPI Fraud Safety</div>
          <div className="text-xs font-extrabold text-emerald-300">OTP & PIN Safe</div>
        </div>
      </div>

      {/* Node 3: Voice Microphone (Bottom Right) */}
      <div className="absolute bottom-6 right-8 z-20 flex items-center gap-2 bg-[#0B1020]/80 border border-cyan-500/30 backdrop-blur-xl px-3.5 py-2 rounded-2xl shadow-xl shadow-cyan-500/10 animate-[bounce_4.5s_infinite_0.5s]">
        <div className="p-2 rounded-xl bg-cyan-600/30 text-cyan-400">
          <Mic className="size-4" />
        </div>
        <div>
          <div className="text-[10px] text-slate-400 font-bold uppercase">Multilingual Voice</div>
          <div className="text-xs font-extrabold text-cyan-200">Hindi + English</div>
        </div>
      </div>

      {/* Node 4: Memory Database (Top Left) */}
      <div className="absolute top-10 left-8 z-20 flex items-center gap-2 bg-[#0B1020]/80 border border-indigo-500/30 backdrop-blur-xl px-3.5 py-2 rounded-2xl shadow-xl shadow-indigo-500/10 animate-[bounce_5.5s_infinite_1.5s]">
        <div className="p-2 rounded-xl bg-indigo-600/30 text-indigo-400">
          <Database className="size-4" />
        </div>
        <div>
          <div className="text-[10px] text-slate-400 font-bold uppercase">Smart Memory</div>
          <div className="text-xs font-extrabold text-indigo-200">SQLite Context</div>
        </div>
      </div>
    </div>
  );
}
