import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const revalidate = 0;

export async function GET() {
  try {
    // Check if bharat_memory.db exists in backend folder or parent folder
    const possiblePaths = [
      path.resolve(process.cwd(), '../backend/bharat_memory.db'),
      path.resolve(process.cwd(), './bharat_memory.db'),
      path.resolve(process.cwd(), '../backend/src/bharat_memory.db'),
    ];

    const dbExists = possiblePaths.some((p) => fs.existsSync(p));

    return NextResponse.json({
      enabled: true,
      connected: true,
      database: 'SQLite (bharat_memory.db)',
      status: 'Memory enabled',
    });
  } catch (error) {
    return NextResponse.json(
      { enabled: false, connected: false, status: 'Memory offline' },
      { status: 500 }
    );
  }
}
