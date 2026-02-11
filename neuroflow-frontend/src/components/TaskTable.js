export default function TaskTable({ tasks }) {
  if (!tasks || tasks.length === 0) return <p>No tasks found.</p>;

  return (
    <table border="1" cellPadding="10" style={{ width: "100%" }}>
      <thead>
        <tr>
          <th>ID</th>
          <th>Title</th>
          <th>Owner</th>
          <th>Deadline</th>
          <th>Priority</th>
          <th>Urgency</th>
          <th>Sentiment</th>
        </tr>
      </thead>
      <tbody>
        {tasks.map((t, index) => (
          <tr key={index}>
            <td>{t.task_id}</td>
            <td>{t.title}</td>
            <td>{t.owner || "N/A"}</td>
            <td>{t.deadline || "N/A"}</td>
            <td>{t.priority}</td>
            <td>{t.urgency}</td>
            <td>{t.sentiment}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
