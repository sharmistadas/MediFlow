import Modal from './Modal';

export default function ConfirmDialog({ show, title, message, onConfirm, onCancel, loading }) {
  return (
    <Modal
      show={show}
      title={title || 'Are you sure?'}
      onClose={onCancel}
      footer={
        <>
          <button className="btn btn-outline-secondary" onClick={onCancel}>Cancel</button>
          <button className="btn btn-danger" onClick={onConfirm} disabled={loading}>
            {loading ? 'Please wait...' : 'Confirm delete'}
          </button>
        </>
      }
    >
      <p className="mb-0">{message}</p>
    </Modal>
  );
}
