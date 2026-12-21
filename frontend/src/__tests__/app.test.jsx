import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import App from '../App'
import { AppProvider } from '../context/AppContext'

let calls
beforeEach(() => {
  localStorage.clear(); calls = []
  global.fetch = vi.fn(async (url, opts = {}) => {
    calls.push({ url, opts }); const u = String(url); const lang = (u.match(/lang=(\w+)/) || [])[1] || 'en'
    const data = u.includes('/languages') ? [{ code: 'en', greeting: 'Hello EN' }, { code: 'hi', greeting: 'नमस्ते HI' }, { code: 'kn', greeting: 'ನಮಸ್ಕಾರ KN' }]
      : u.includes('/categories') ? [{ id: 1, name: 'Attendance', label: lang === 'hi' ? 'उपस्थिति' : 'Attendance' }]
      : u.includes('/faqs/popular') || u.includes('/faqs/recent') || u.includes('/conversations') ? []
      : u.includes('/faqs') ? [{ id: 1, category: 'Attendance', category_label: lang === 'hi' ? 'उपस्थिति' : 'Attendance', title: 'Sample question', answer: 'Sample answer' }, { id: 2, category: 'Attendance', title: 'Second', answer: 'Two' }]
      : u.includes('/chat') ? { conversation_id: 1, message_id: 7, answer: 'Answer X', matched: true, faq: { id: 1, title: 'Sample question', category: 'Attendance' }, related: [{ id: 2, title: 'Related Q' }] }
      : { ok: true }
    return { ok: true, status: 200, json: async () => data }
  })
})
afterEach(cleanup)
const show = path => render(<MemoryRouter initialEntries={[path]}><AppProvider><App /></AppProvider></MemoryRouter>)

test('chat greets in English and switches to Hindi, persisting the choice', async () => {
  show('/chat'); expect(await screen.findByText('Hello EN')).toBeTruthy()
  fireEvent.change(screen.getByLabelText('Language'), { target: { value: 'hi' } })
  expect(await screen.findByText('नमस्ते HI')).toBeTruthy()
  expect(localStorage.getItem('cc_lang')).toBe('hi'); expect(document.documentElement.lang).toBe('hi'); expect(document.title).toContain('बुद्धिमान')
})

test('sending a question shows the answer, related questions, and posts feedback', async () => {
  show('/chat'); await screen.findByText('Hello EN')
  fireEvent.change(screen.getByPlaceholderText('Type your question…'), { target: { value: 'how many classes can I miss' } })
  fireEvent.click(screen.getByRole('button', { name: /send/i }))
  expect(await screen.findByText('Answer X')).toBeTruthy(); expect(screen.getByText('Related Q')).toBeTruthy()
  const chat = calls.find(c => String(c.url).endsWith('/chat')); expect(JSON.parse(chat.opts.body)).toMatchObject({ message: 'how many classes can I miss', language: 'en' })
  fireEvent.click(screen.getByRole('button', { name: 'Helpful' }))
  await waitFor(() => expect(JSON.parse(calls.find(c => String(c.url).endsWith('/feedback')).opts.body)).toEqual({ message_id: 7, helpful: true }))
})

test('explorer shows translated category labels and sends the search text', async () => {
  localStorage.setItem('cc_lang', 'hi'); show('/explorer')
  expect((await screen.findAllByText('उपस्थिति')).length).toBeGreaterThan(0)
  fireEvent.change(screen.getByPlaceholderText('FAQ खोजें…'), { target: { value: 'fees' } })
  await waitFor(() => expect(calls.some(c => String(c.url).includes('q=fees') && String(c.url).includes('lang=hi'))).toBe(true))
})

test('theme toggle switches dark mode and persists it', async () => {
  show('/'); fireEvent.click(screen.getByLabelText('Toggle theme'))
  expect(document.documentElement.classList.contains('dark')).toBe(true); expect(localStorage.getItem('cc_theme')).toBe('dark')
})

test('landing page tagline follows the saved language', async () => {
  localStorage.setItem('cc_lang', 'kn'); show('/')
  expect(await screen.findByText('ನಿಮ್ಮ ಕ್ಯಾಂಪಸ್ ಪ್ರಶ್ನೆಗಳಿಗೆ ಬುದ್ಧಿವಂತ ಉತ್ತರ.')).toBeTruthy()
})

test('clearing a chat asks in a styled dialog, can be cancelled, and deletes on confirm', async () => {
  show('/chat'); await screen.findByText('Hello EN')
  fireEvent.change(screen.getByPlaceholderText('Type your question…'), { target: { value: 'hi there' } })
  fireEvent.click(screen.getByRole('button', { name: /send/i })); await screen.findByText('Answer X')
  fireEvent.click(screen.getByRole('button', { name: 'Clear' }))
  const dialog = screen.getByRole('dialog'); expect(within(dialog).getByText('Clear this conversation?')).toBeTruthy()
  fireEvent.click(within(dialog).getByRole('button', { name: 'Cancel' })); expect(screen.queryByRole('dialog')).toBeNull(); expect(screen.getByText('Answer X')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Clear' })); fireEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Clear' }))
  await waitFor(() => expect(screen.queryByText('Answer X')).toBeNull())
  expect(calls.some(c => c.opts.method === 'DELETE' && String(c.url).includes('/conversations/1'))).toBe(true)
})

test('landing page shows supported languages and the NLP steps in the saved language', async () => {
  localStorage.setItem('cc_lang', 'hi'); show('/')
  expect(await screen.findByText('समर्थित भाषाएँ')).toBeTruthy(); expect(screen.getByText('TF-IDF वेक्टर बनाना (शब्द + अक्षर)')).toBeTruthy()
  expect(screen.getByText('ಕನ್ನಡ')).toBeTruthy()
})

test('navbar has a Features link that targets the landing features section', () => {
  show('/'); expect(screen.getAllByText('Features')[0].closest('a').getAttribute('href')).toContain('#features')
})

test('mobile history drawer opens, and tapping the backdrop closes it', async () => {
  show('/chat'); await screen.findByText('Hello EN')
  fireEvent.click(screen.getByLabelText('History')); expect(document.querySelector('aside').className).toContain('absolute')
  fireEvent.click(screen.getByTestId('drawer-backdrop')); expect(document.querySelector('aside').className).toContain('hidden'); expect(screen.queryByTestId('drawer-backdrop')).toBeNull()
})
