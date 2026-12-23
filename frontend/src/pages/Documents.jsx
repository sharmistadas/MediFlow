import { useEffect, useRef, useState } from 'react';
import { FaFileUpload, FaRedo, FaTrash } from 'react-icons/fa';
import Alert from '../components/Alert';
import Badge from '../components/Badge';
import ConfirmDialog from '../components/ConfirmDialog';
import DataTable from '../components/DataTable';
import { errorMessage } from '../services/api';
import * as documentService from '../services/documentService';
import { formatDate } from '../utils/format';

export default function Documents() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [deleteId, setDeleteId] = useState(null);
  const fileRef = useRef(null);

  const load = () => {
    documentService.getDocuments()
      .then(setRows)
      .catch((err) => setError(errorMessage(err)));
  };
  useEffect(load, []);

  const upload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const created = await documentService.uploadDocument(file);
      setNotice(`${created.title} processed with ${created.chunk_count} RAG chunks.`);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = '';
    }
  };

  const reprocess = async (id) => {
    setBusy(true);
    try {
      const updated = await documentService.reprocessDocument(id);
      setNotice(`Re-indexed ${updated.title}: ${updated.chunk_count} chunks.`);
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const remove = async () => {
    setBusy(true);
    try {
      await documentService.deleteDocument(deleteId);
      setDeleteId(null);
      setNotice('Document and its SQL chunks deleted.');
      load();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const columns = [
    { key: 'document_id', label: 'ID' },
    { key: 'title', label: 'Title' },
    { key: 'file_type', label: 'Type' },
    { key: 'file_size_bytes', label: 'Size', render: (r) => `${(r.file_size_bytes / 1024).toFixed(1)} KB` },
    { key: 'chunk_count', label: 'Chunks' },
    { key: 'processing_status', label: 'Status', render: (r) => <Badge value={r.processing_status} /> },
    { key: 'created_at', label: 'Uploaded', render: (r) => formatDate(r.created_at) },
    { key: 'actions', label: 'Actions', render: (r) => <div className="d-flex gap-2">
      <button className="btn btn-sm btn-outline-primary" onClick={() => reprocess(r.document_id)} title="Re-index"><FaRedo /></button>
      <button className="btn btn-sm btn-outline-danger" onClick={() => setDeleteId(r.document_id)}><FaTrash /></button>
    </div> },
  ];

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div><h2 className="mf-page-title">Documents</h2><p className="mf-subtitle mb-0">PDF and TXT knowledge files indexed into SQL for the AI assistant</p></div>
        <label className="btn btn-primary mb-0"><FaFileUpload className="me-2" />{busy ? 'Processing...' : 'Upload document'}
          <input ref={fileRef} type="file" accept=".pdf,.txt" hidden onChange={upload} disabled={busy} />
        </label>
      </div>
      <Alert message={error} onClose={() => setError('')} />
      <Alert message={notice} type="success" onClose={() => setNotice('')} />
      <div className="alert alert-info small">Maximum upload size: 10 MB. Text and PDF files are extracted, chunked, embedded and stored in <code>document_chunks</code>. Deleting a document removes its chunks automatically (SQL cascade).</div>
      <div className="mf-card">
        <DataTable columns={columns} rows={rows} loading={false} keyField="document_id" />
      </div>
      <ConfirmDialog show={Boolean(deleteId)} loading={busy} message="Delete this document and all of its RAG chunks?" onCancel={() => setDeleteId(null)} onConfirm={remove} />
    </>
  );
}
