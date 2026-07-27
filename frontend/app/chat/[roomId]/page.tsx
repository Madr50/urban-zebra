export default function SecureChatPage({ params }: { params: { roomId: string } }) {
  const { roomId } = params;

  return (
    <main className="shell">
      <section className="card hero-main">
        <span className="eyebrow">Secure Chat</span>
        <h1 className="title" style={{ maxWidth: "14ch" }}>Room {roomId}</h1>
        <p className="subtext">This screen will render the anonymous escrow conversation, read receipts, attachment support, and dispute-grade log history.</p>
      </section>
    </main>
  );
}
