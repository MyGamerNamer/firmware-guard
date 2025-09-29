export async function POST() {
  try {
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_BASE_URL || 'http://127.0.0.1:8000';
    
    const response = await fetch(`${backendUrl}/reports/export`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`Backend responded with status: ${response.status}`);
    }

    const data = await response.json();
    
    // Return the data with proper headers for download
    return new Response(JSON.stringify(data, null, 2), {
      status: 200,
      headers: {
        'Content-Type': 'application/json',
        'Content-Disposition': 'attachment; filename=fwguard-report.json',
      },
    });
  } catch (error) {
    console.error('Export API error:', error);
    return Response.json(
      { error: 'Failed to export report' },
      { status: 500 }
    );
  }
}