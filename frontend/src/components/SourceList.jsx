import { FaFileAlt } from 'react-icons/fa';

export default function SourceList({ sources = [] }) {
  if (!sources.length) return null;
  return (
    <div className="mt-2 border-top pt-2">
      <small className="text-muted d-block mb-1">Sources</small>
      {sources.map((source, index) => (
        <div key={`${source.source}-${index}`} className="mf-source">
          <FaFileAlt className="me-1" />
          <strong>{source.document_title}</strong> · {source.source} · score {source.score}
        </div>
      ))}
    </div>
  );
}
