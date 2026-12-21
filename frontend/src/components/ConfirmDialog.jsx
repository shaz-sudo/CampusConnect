export default function ConfirmDialog({ open, title, confirmLabel, cancelLabel, onConfirm, onCancel }) {
  if (!open) return null
  return <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4" onClick={onCancel}>
    <div role="dialog" aria-modal="true" aria-label={title} className="card w-full max-w-sm p-5" onClick={e => e.stopPropagation()}>
      <p className="mb-4 font-medium">{title}</p>
      <div className="flex justify-end gap-2"><button className="btn-ghost" onClick={onCancel}>{cancelLabel}</button><button className="btn" onClick={onConfirm}>{confirmLabel}</button></div></div></div>
}
