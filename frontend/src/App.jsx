import { useState, useEffect } from 'react'

const EMPTY_FORM = { name: '', email: '', phone: '' }

export default function App() {
  const [contacts, setContacts] = useState([])
  const [form, setForm] = useState(EMPTY_FORM)
  const [editingId, setEditingId] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const fetchContacts = async () => {
    const res = await fetch('/api/contacts')
    const data = await res.json()
    setContacts(data)
  }

  useEffect(() => { fetchContacts() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const url = editingId ? `/api/contacts/${editingId}` : '/api/contacts'
      const method = editingId ? 'PUT' : 'POST'
      const res = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Error al guardar')
      }
      setForm(EMPTY_FORM)
      setEditingId(null)
      await fetchContacts()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = (contact) => {
    setEditingId(contact.id)
    setForm({ name: contact.name, email: contact.email, phone: contact.phone || '' })
    setError('')
  }

  const handleCancel = () => {
    setEditingId(null)
    setForm(EMPTY_FORM)
    setError('')
  }

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar este contacto?')) return
    await fetch(`/api/contacts/${id}`, { method: 'DELETE' })
    await fetchContacts()
  }

  return (
    <div className="app">
      <h1>Lista de Contactos</h1>

      <form onSubmit={handleSubmit}>
        <input
          placeholder="Nombre *"
          value={form.name}
          onChange={e => setForm({ ...form, name: e.target.value })}
          required
        />
        <input
          placeholder="Email *"
          type="email"
          value={form.email}
          onChange={e => setForm({ ...form, email: e.target.value })}
          required
        />
        <input
          placeholder="Teléfono"
          value={form.phone}
          onChange={e => setForm({ ...form, phone: e.target.value })}
        />
        <div className="form-actions">
          <button type="submit" disabled={loading}>
            {editingId ? 'Actualizar' : 'Agregar'}
          </button>
          {editingId && (
            <button type="button" className="btn-cancel" onClick={handleCancel}>
              Cancelar
            </button>
          )}
        </div>
        {error && <p className="error">{error}</p>}
      </form>

      <div className="contacts">
        {contacts.length === 0 && (
          <p className="empty">No hay contactos aún. Agrega el primero.</p>
        )}
        {contacts.map(contact => (
          <div key={contact.id} className={`contact-card ${editingId === contact.id ? 'editing' : ''}`}>
            <div className="contact-info">
              <strong>{contact.name}</strong>
              <span>{contact.email}</span>
              {contact.phone && <span>{contact.phone}</span>}
            </div>
            <div className="actions">
              <button className="btn-edit" onClick={() => handleEdit(contact)}>Editar</button>
              <button className="btn-delete" onClick={() => handleDelete(contact.id)}>Eliminar</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
