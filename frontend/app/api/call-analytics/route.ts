import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';

export const revalidate = 0;

export async function GET() {
  try {
    const possibleDbPaths = [
      path.resolve(process.cwd(), '../backend/bharat_memory.db'),
      path.resolve(process.cwd(), './bharat_memory.db'),
      path.resolve(process.cwd(), '../backend/src/bharat_memory.db'),
    ];

    const dbPath = possibleDbPaths.find((p) => fs.existsSync(p)) || possibleDbPaths[0];
    const backendDir = path.resolve(process.cwd(), '../backend');
    const pyCmd = `python -c "import sys, json; sys.path.insert(0, 'src'); import memory_service; print(json.dumps(memory_service.get_call_stats(r'${dbPath}')))"`;

    let stdout = '';
    try {
      stdout = execSync(pyCmd, { cwd: backendDir, encoding: 'utf-8' });
    } catch {
      stdout = execSync(pyCmd.replace(/^python /, 'python3 '), { cwd: backendDir, encoding: 'utf-8' });
    }

    const stats = JSON.parse(stdout.trim());
    return NextResponse.json({
      total: stats.total ?? 0,
      success: stats.success ?? 0,
      failed: stats.failed ?? 0,
      success_rate: stats.success_rate ?? 0.0,
    });
  } catch (error: any) {
    return NextResponse.json(
      {
        success: false,
        total: 0,
        successCount: 0,
        failed: 0,
        success_rate: 0.0,
        error: 'Failed to fetch call analytics',
        details: error?.message || String(error),
      },
      { status: 500 }
    );
  }
}
