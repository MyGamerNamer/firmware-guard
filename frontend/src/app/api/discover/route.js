export async function POST() {
  try {
    const backendUrl = process.env.NEXT_PUBLIC_BACKEND_BASE_URL || 'http://127.0.0.1:8000';
    
    const response = await fetch(`${backendUrl}/discover/run`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      throw new Error(`Backend responded with status: ${response.status}`);
    }

    const data = await response.json();
    return Response.json(data);
  } catch (error) {
    console.error('Discovery API error:', error);
    return Response.json(
      { error: 'Failed to run discovery' },
      { status: 500 }
    );
  }
}