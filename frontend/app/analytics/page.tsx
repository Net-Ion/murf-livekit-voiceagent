'use client';

import React, { useEffect, useState, useCallback } from 'react';
import Link from 'next/link';
import {
  Landmark,
  PhoneCall,
  CheckCircle2,
  XCircle,
  TrendingUp,
  RefreshCw,
  ArrowLeft,
  ShieldCheck,
  Activity,
  BarChart2,
} from 'lucide-react';
import { ThemeToggle } from '@/components/app/theme-toggle';

interface CallAnalyticsData {
  total: number;
  success: number;
  failed: number;
  success_rate: number;
}

export default function AnalyticsPage() {
  const [data, setData] = useState<CallAnalyticsData>({
    total: 0,
    success: 0,
    failed: 0,
    success_rate: 0,
  });
  const [loading, setLoading] = useState<boolean>(true);
  const [lastRefreshed, setLastRefreshed] = useState<Date | null>(null);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);

  const fetchAnalytics = useCallback(async () => {
    setIsRefreshing(true);
    try {
      const res = await fetch('/api/call-analytics', { cache: 'no-store' });
      if (res.ok) {
        const json = await res.json();
        setData({
          total: json.total ?? 0,
          success: json.success ?? json.successCount ?? 0,
          failed: json.failed ?? 0,
          success_rate: json.success_rate ?? 0.0,
        });
        setLastRefreshed(new Date());
      }
    } catch (err) {
      console.error('Failed to fetch analytics:', err);
    } finally {
      setLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalytics();
    const interval = setInterval(fetchAnalytics, 3000);
    return () => clearInterval(interval);
  }, [fetchAnalytics]);

  return (
    <div className="min-h-screen w-full bg-slate-50 dark:bg-[#050816] text-slate-900 dark:text-white flex flex-col selection:bg-blue-600 selection:text-white relative overflow-x-hidden transition-colors duration-300">
      {/* Background Texture & Glow Blobs */}
      <div className="fixed inset-0 pointer-events-none z-0">
        <div className="absolute top-0 left-1/4 size-[500px] bg-blue-600/10 dark:bg-blue-600/10 rounded-full blur-[140px]" />
        <div className="absolute top-1/3 right-10 size-[450px] bg-cyan-500/10 dark:bg-cyan-500/10 rounded-full blur-[120px]" />
        <div className="absolute bottom-10 left-10 size-[500px] bg-indigo-600/10 dark:bg-indigo-600/10 rounded-full blur-[160px]" />
        <div
          className="absolute inset-0 opacity-[0.03] dark:opacity-[0.03]"
          style={{
            backgroundImage: `radial-gradient(rgba(59, 130, 246, 0.4) 1px, transparent 1px)`,
            backgroundSize: '24px 24px',
          }}
        />
      </div>

      {/* Top Header */}
      <header className="sticky top-0 z-50 w-full bg-white/80 dark:bg-[#050816]/80 backdrop-blur-xl border-b border-slate-200/80 dark:border-blue-900/30 px-6 lg:px-16 py-4 flex items-center justify-between transition-all duration-300">
        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="flex items-center gap-2 text-slate-700 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white bg-slate-100 dark:bg-blue-900/30 border border-slate-200 dark:border-blue-500/20 hover:border-blue-400/40 px-3 py-1.5 rounded-full text-xs font-semibold transition-all mr-2"
          >
            <ArrowLeft className="size-4" />
            Back Home
          </Link>
          <div className="bg-gradient-to-tr from-blue-600 to-cyan-400 p-2.5 rounded-2xl shadow-lg shadow-blue-500/20 text-white">
            <Landmark className="size-6" />
          </div>
          <div>
            <div className="font-extrabold text-lg tracking-tight text-slate-900 dark:text-white flex items-center gap-2">
              Bharat Finance Saathi
              <span className="text-[10px] bg-blue-500/10 dark:bg-cyan-500/20 text-blue-700 dark:text-cyan-300 border border-blue-400/30 px-2 py-0.5 rounded-full font-bold uppercase tracking-wider">
                DAY 8 • CALL ANALYTICS
              </span>
            </div>
            <div className="text-xs font-semibold text-blue-600 dark:text-cyan-400">कॉल एनालिटिक्स डैशबोर्ड</div>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <ThemeToggle showLabel />
          <div className="hidden sm:flex items-center gap-2 text-xs text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-[#0B1020]/80 border border-slate-200 dark:border-blue-500/20 px-3.5 py-1.5 rounded-full">
            <span className="size-2 rounded-full bg-emerald-500 dark:bg-emerald-400 animate-pulse" />
            <span>Auto-Refreshing Every 3s</span>
          </div>

          <button
            onClick={fetchAnalytics}
            disabled={isRefreshing}
            className="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white text-xs font-bold px-4 py-2 rounded-full shadow-lg shadow-blue-600/30 hover:shadow-blue-500/50 transition-all duration-300 disabled:opacity-50 cursor-pointer"
          >
            <RefreshCw className={`size-3.5 ${isRefreshing ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10 flex-1 w-full max-w-7xl mx-auto px-6 lg:px-12 py-10 flex flex-col gap-10">
        {/* Title & Banner */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 dark:border-blue-900/30 pb-6">
          <div>
            <div className="inline-flex items-center gap-2 bg-blue-50 dark:bg-blue-500/10 border border-blue-200 dark:border-blue-400/20 px-3 py-1 rounded-full text-xs font-bold text-blue-700 dark:text-cyan-300 mb-3">
              <BarChart2 className="size-3.5" />
              REAL-TIME PERFORMANCE MONITORING
            </div>
            <h1 className="text-3xl md:text-4xl font-extrabold text-slate-900 dark:text-white tracking-tight">
              Call Analytics Dashboard
            </h1>
            <p className="text-slate-600 dark:text-slate-400 text-sm mt-1 font-medium">
              Live statistics tracked across Murf AI Voice Agent customer interactions.
            </p>
          </div>

          {lastRefreshed && (
            <div className="text-xs text-slate-600 dark:text-slate-400 flex items-center gap-1.5 bg-white dark:bg-[#0B1020]/60 border border-slate-200 dark:border-blue-900/30 px-3.5 py-2 rounded-xl self-start md:self-auto shadow-xs">
              <Activity className="size-3.5 text-blue-600 dark:text-cyan-400" />
              <span>Last updated: {lastRefreshed.toLocaleTimeString()}</span>
            </div>
          )}
        </div>

        {/* 4 Metric Cards Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {/* Card 1: Total Calls */}
          <div className="bg-white dark:bg-[#0B1020]/90 border border-slate-200 dark:border-blue-500/25 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-blue-500/5 dark:shadow-blue-500/10 flex flex-col justify-between relative overflow-hidden group hover:border-blue-400 dark:hover:border-blue-500/50 transition-all duration-300">
            <div className="absolute top-0 right-0 size-24 bg-blue-500/10 rounded-full blur-2xl pointer-events-none" />
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Total Calls</span>
              <div className="size-11 rounded-2xl bg-blue-100 dark:bg-blue-600/20 border border-blue-200 dark:border-blue-500/30 flex items-center justify-center text-blue-600 dark:text-blue-400 group-hover:scale-110 transition-transform">
                <PhoneCall className="size-5" />
              </div>
            </div>
            <div>
              <div className="text-4xl font-black text-slate-900 dark:text-white tracking-tight mb-1">
                {loading ? '...' : data.total}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">All recorded agent sessions</p>
            </div>
          </div>

          {/* Card 2: Successful Calls */}
          <div className="bg-white dark:bg-[#0B1020]/90 border border-slate-200 dark:border-emerald-500/25 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-emerald-500/5 dark:shadow-emerald-500/10 flex flex-col justify-between relative overflow-hidden group hover:border-emerald-400 dark:hover:border-emerald-500/50 transition-all duration-300">
            <div className="absolute top-0 right-0 size-24 bg-emerald-500/10 rounded-full blur-2xl pointer-events-none" />
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">Successful Calls</span>
              <div className="size-11 rounded-2xl bg-emerald-100 dark:bg-emerald-600/20 border border-emerald-200 dark:border-emerald-500/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400 group-hover:scale-110 transition-transform">
                <CheckCircle2 className="size-5" />
              </div>
            </div>
            <div>
              <div className="text-4xl font-black text-emerald-600 dark:text-emerald-400 tracking-tight mb-1">
                {loading ? '...' : data.success}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">Eligibility or checklist completed</p>
            </div>
          </div>

          {/* Card 3: Failed Calls */}
          <div className="bg-white dark:bg-[#0B1020]/90 border border-slate-200 dark:border-rose-500/25 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-rose-500/5 dark:shadow-rose-500/10 flex flex-col justify-between relative overflow-hidden group hover:border-rose-400 dark:hover:border-rose-500/50 transition-all duration-300">
            <div className="absolute top-0 right-0 size-24 bg-rose-500/10 rounded-full blur-2xl pointer-events-none" />
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs font-bold uppercase tracking-wider text-rose-700 dark:text-rose-400">Failed Calls</span>
              <div className="size-11 rounded-2xl bg-rose-100 dark:bg-rose-600/20 border border-rose-200 dark:border-rose-500/30 flex items-center justify-center text-rose-600 dark:text-rose-400 group-hover:scale-110 transition-transform">
                <XCircle className="size-5" />
              </div>
            </div>
            <div>
              <div className="text-4xl font-black text-rose-600 dark:text-rose-400 tracking-tight mb-1">
                {loading ? '...' : data.failed}
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">Early disconnect / incomplete flow</p>
            </div>
          </div>

          {/* Card 4: Success Rate */}
          <div className="bg-white dark:bg-[#0B1020]/90 border border-slate-200 dark:border-cyan-500/25 backdrop-blur-xl p-6 rounded-3xl shadow-lg shadow-cyan-500/5 dark:shadow-cyan-500/10 flex flex-col justify-between relative overflow-hidden group hover:border-cyan-400 dark:hover:border-cyan-500/50 transition-all duration-300">
            <div className="absolute top-0 right-0 size-24 bg-cyan-500/10 rounded-full blur-2xl pointer-events-none" />
            <div className="flex items-center justify-between mb-4">
              <span className="text-xs font-bold uppercase tracking-wider text-blue-700 dark:text-cyan-400">Success Rate</span>
              <div className="size-11 rounded-2xl bg-cyan-100 dark:bg-cyan-600/20 border border-cyan-200 dark:border-cyan-500/30 flex items-center justify-center text-blue-600 dark:text-cyan-400 group-hover:scale-110 transition-transform">
                <TrendingUp className="size-5" />
              </div>
            </div>
            <div>
              <div className="text-4xl font-black text-blue-700 dark:text-cyan-300 tracking-tight mb-1">
                {loading ? '...' : `${data.success_rate}%`}
              </div>
              {/* Progress bar visualizer */}
              <div className="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-2 mt-2 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-blue-500 to-cyan-400 h-full rounded-full transition-all duration-500"
                  style={{ width: `${Math.min(100, Math.max(0, data.success_rate))}%` }}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Detailed Explanation & Breakdown Section */}
        <section className="bg-white dark:bg-gradient-to-br dark:from-[#0B1020]/90 dark:via-[#10182B]/80 dark:to-[#050816]/90 border border-slate-200 dark:border-blue-500/20 backdrop-blur-2xl rounded-3xl p-8 shadow-xl dark:shadow-2xl">
          <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <Activity className="size-5 text-blue-600 dark:text-cyan-400" />
            Call Outcome Classification Criteria
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
            <div className="bg-emerald-50/60 dark:bg-[#050816]/60 border border-emerald-200 dark:border-emerald-500/20 p-5 rounded-2xl flex flex-col gap-2">
              <div className="flex items-center gap-2 text-emerald-700 dark:text-emerald-400 font-bold text-base">
                <CheckCircle2 className="size-5" />
                <span>Success Criteria (outcome = &quot;success&quot;)</span>
              </div>
              <p className="text-slate-700 dark:text-slate-300 text-xs leading-relaxed">
                Triggered automatically when the caller successfully completes either:
              </p>
              <ul className="list-disc list-inside text-xs text-slate-600 dark:text-slate-400 flex flex-col gap-1.5 mt-1 font-medium">
                <li>
                  <strong className="text-slate-900 dark:text-white">MUDRA Loan Eligibility Check</strong>: Caller provides required details and eligibility is evaluated.
                </li>
                <li>
                  <strong className="text-slate-900 dark:text-white">Document Checklist Request</strong>: Caller receives document guidance for Shishu, Kishor, or Tarun categories.
                </li>
              </ul>
            </div>

            <div className="bg-rose-50/60 dark:bg-[#050816]/60 border border-rose-200 dark:border-rose-500/20 p-5 rounded-2xl flex flex-col gap-2">
              <div className="flex items-center gap-2 text-rose-700 dark:text-rose-400 font-bold text-base">
                <XCircle className="size-5" />
                <span>Failed Criteria (outcome = &quot;failed&quot;)</span>
              </div>
              <p className="text-slate-700 dark:text-slate-300 text-xs leading-relaxed">
                Triggered automatically when the session terminates without completing an eligibility or checklist task:
              </p>
              <ul className="list-disc list-inside text-xs text-slate-600 dark:text-slate-400 flex flex-col gap-1.5 mt-1 font-medium">
                <li>
                  <strong className="text-slate-900 dark:text-white">Early Disconnect</strong>: Caller hangs up before completing any goal.
                </li>
                <li>
                  <strong className="text-slate-900 dark:text-white">Refusal / Abort</strong>: Caller declines to proceed or exits conversation.
                </li>
              </ul>
            </div>
          </div>

          {/* Privacy Disclaimer Footer */}
          <div className="mt-8 pt-6 border-t border-slate-200 dark:border-blue-900/30 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-600 dark:text-slate-400">
            <div className="flex items-center gap-2 text-emerald-700 dark:text-emerald-400 font-semibold">
              <ShieldCheck className="size-4 shrink-0" />
              <span>100% Privacy Compliant • No OTPs, PINs, phone numbers, or conversation transcripts stored or displayed</span>
            </div>
            <div className="text-slate-500 dark:text-slate-500 font-mono text-[11px]">
              SQLite Database: <code className="text-slate-800 dark:text-slate-300">bharat_memory.db &gt; call_analytics</code>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
