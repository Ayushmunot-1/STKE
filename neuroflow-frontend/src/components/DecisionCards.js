export default function DecisionCards({ decisions }) {
  if (!decisions || decisions.length === 0) return <p>No decisions found.</p>;

  return (
    <div style={{ display: "flex", gap: "15px", flexWrap: "wrap" }}>
      {decisions.map((d, index) => (
        <div
          key={index}
          style={{
            border: "1px solid gray",
            padding: "15px",
            borderRadius: "10px",
            width: "250px",
          }}
        >
          <h4>Decision</h4>
          <p>{d.decision_text}</p>
        </div>
      ))}
    </div>
  );
}
