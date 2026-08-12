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
    const pyCmd = `python -c "import sys, json; sys.path.insert(0, 'src'); import memory_service; print(json.dumps(memory_service.get_open_escalations(r'${dbPath}')))"`;

    let stdout = '';
    try {
      stdout = execSync(pyCmd, { cwd: backendDir, encoding: 'utf-8' });
    } catch {
      stdout = execSync(pyCmd.replace(/^python /, 'python3 '), { cwd: backendDir, encoding: 'utf-8' });
    }

    const escalations = JSON.parse(stdout.trim());
    return NextResponse.json({
      success: true,
      count: escalations.length,
      escalations,
    });
  } catch (error: any) {
    return NextResponse.json(
      {
        success: false,
        error: 'Failed to fetch open escalations',
        details: error?.message || String(error),
      },
      { status: 500 }
    );
  }
}
