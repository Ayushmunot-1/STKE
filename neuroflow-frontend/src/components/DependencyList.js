export default function DependencyList({ dependencies }) {
  if (!dependencies || dependencies.length === 0)
    return <p>No dependencies found.</p>;

  return (
    <ul>
      {dependencies.map((dep, index) => (
        <li key={index}>
          <b>{dep.task}</b> depends on <b>{dep.depends_on}</b>
        </li>
      ))}
    </ul>
  );
}
