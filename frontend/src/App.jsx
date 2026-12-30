
import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [transactions, setTransactions] = useState([])
  const [editingId, setEditingId] = useState(null)
  const [monthlySummary, setMonthlySummary] = useState(null)

const [selectedMonth, setSelectedMonth] = useState(() => {
  const today = new Date()

  return `${today.getFullYear()}-${String(
    today.getMonth() + 1
  ).padStart(2, '0')}`
})

  const [notification, setNotification] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [typeFilter, setTypeFilter] = useState('all')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  const [formData, setFormData] = useState({
    title: '',
    amount: '',
    type: 'expense',
    category: ''
  })

  const handleInputChange = (event) => {
    const { name, value } = event.target

    setFormData((previousData) => ({
      ...previousData,
      [name]: value
    }))
  }

  const handleEdit = (transaction) => {
    setEditingId(transaction.id)

    setFormData({
      title: transaction.title,
      amount: transaction.amount,
      type: transaction.type,
      category: transaction.category
    })
  }

  const handleCancelEdit = () => {
    setEditingId(null)

    setFormData({
      title: '',
      amount: '',
      type: 'expense',
      category: ''
    })
  }

  const handleDelete = async (transactionId) => {
    const confirmDelete = window.confirm(
  'Are you sure you want to delete this transaction?'
)

if (!confirmDelete) return
    try {
      const response = await fetch(
        `http://127.0.0.1:8002/transactions/${transactionId}`,
        {
          method: 'DELETE'
        }
      )

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      await fetchTransactions()
      setNotification('Transaction deleted successfully!')

    } catch (error) {
      console.error('Error deleting transaction:', error)
      setNotification('Error deleting transaction. Please try again.')
    }
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setNotification('')
    setIsSubmitting(true)

    try {
      const isEditing = editingId !== null

      const response = await fetch(
        isEditing
          ? `http://127.0.0.1:8002/transactions/${editingId}`
          : 'http://127.0.0.1:8002/transactions/',
        {
          method: isEditing ? 'PUT' : 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(formData)
        }
      )

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      await response.json()
      await fetchTransactions()

      setNotification(
        isEditing
          ? 'Transaction updated successfully!'
          : 'Transaction added successfully!'
      )

      setFormData({
        title: '',
        amount: '',
        type: 'expense',
        category: ''
      })

      setEditingId(null)

    } catch (error) {
      console.error('Error saving transaction:', error)
      setNotification('Error saving transaction. Please try again.')

    } finally {
      setIsSubmitting(false)
    }
  }

  const totalIncome = transactions
    .filter((transaction) => transaction.type === 'income')
    .reduce((total, transaction) => total + Number(transaction.amount), 0)

  const totalExpenses = transactions
    .filter((transaction) => transaction.type === 'expense')
    .reduce((total, transaction) => total + Number(transaction.amount), 0)

  const totalBalance = totalIncome - totalExpenses
  const filteredTransactions = transactions.filter((transaction) => {
  const searchValue = searchTerm.toLowerCase()

  const matchesSearch =
    transaction.title.toLowerCase().includes(searchValue) ||
    transaction.category.toLowerCase().includes(searchValue)

  const matchesType =
    typeFilter === 'all' || transaction.type === typeFilter

  const transactionDate = new Date(transaction.transaction_date)
    .toISOString()
    .split('T')[0]

  const matchesStartDate =
    !startDate || transactionDate >= startDate

  const matchesEndDate =
    !endDate || transactionDate <= endDate

  return (
    matchesSearch &&
    matchesType &&
    matchesStartDate &&
    matchesEndDate
  )
})

  const fetchTransactions = async () => {
    try {
      const response = await fetch(
        'http://127.0.0.1:8002/transactions/'
      )

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      const data = await response.json()
      setTransactions(data)

    } catch (error) {
      console.error('Error fetching transactions:', error)
    }
  }


  useEffect(() => {
    async function loadTransactions() {
      await fetchTransactions()
    }

    loadTransactions()
  }, [])

  useEffect(() => {
  const loadMonthlySummary = async () => {
    try {
      const [year, month] = selectedMonth.split('-')

      const response = await fetch(
        `http://127.0.0.1:8002/summary/monthly?year=${year}&month=${Number(month)}`
      )

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      const data = await response.json()
      setMonthlySummary(data)

    } catch (error) {
      console.error('Error fetching monthly summary:', error)
    }
  }

  loadMonthlySummary()
}, [selectedMonth])


  useEffect(() => {
    if (!notification) return

    const timer = setTimeout(() => {
      setNotification('')
    }, 3000)

    return () => clearTimeout(timer)
  }, [notification])

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>Pocketprint.</h2>

        <nav>
          <a href="#" className="active">Dashboard</a>
          <a href="#">Transactions</a>
          <a href="#">Budgets</a>
          <a href="#">Settings</a>
        </nav>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <h1>Dashboard</h1>
          <p>Welcome back!</p>
        </header>

        <section className="overview">

          {notification && (
            <div
              className={`notification ${
                notification.startsWith('Error') ? 'error' : 'success'
              }`}
            >
              {notification}
            </div>
          )}

          <h2>Your financial overview</h2>
          <p>Your money, made easier to understand.</p>
          <div className="monthly-summary">
  <div className="monthly-summary-heading">
    <h2>Monthly Overview</h2>

    <input
      type="month"
      value={selectedMonth}
      onChange={(event) => setSelectedMonth(event.target.value)}
    />
  </div>
{monthlySummary && (
  <div className="summary-cards">
    <div className="summary-card balance">
      <p>Monthly Balance</p>
      <h3>
        {Number(monthlySummary.balance).toLocaleString('en-IN', {
          style: 'currency',
          currency: 'INR'
        })}
      </h3>
    </div>

    <div className="summary-card income">
      <p>Monthly Income</p>
      <h3>
        {Number(monthlySummary.total_income).toLocaleString('en-IN', {
          style: 'currency',
          currency: 'INR'
        })}
      </h3>
    </div>

    <div className="summary-card expense">
      <p>Monthly Expenses</p>
      <h3>
        {Number(monthlySummary.total_expenses).toLocaleString('en-IN', {
          style: 'currency',
          currency: 'INR'
        })}
      </h3>
    </div>
  </div>
)}
</div>

          <div className="summary-cards">
            <div className="summary-card balance">
              <p>Total Balance</p>
              <h3>
                {totalBalance.toLocaleString('en-IN', {
                  style: 'currency',
                  currency: 'INR'
                })}
              </h3>
            </div>

            <div className="summary-card income">
              <p>Total Income</p>
              <h3>
                {totalIncome.toLocaleString('en-IN', {
                  style: 'currency',
                  currency: 'INR'
                })}
              </h3>
            </div>

            <div className="summary-card expense">
              <p>Total Expenses</p>
              <h3>
                {totalExpenses.toLocaleString('en-IN', {
                  style: 'currency',
                  currency: 'INR'
                })}
              </h3>
            </div>
          </div>

          <div className="add-transaction">
            <h2>Add New Transaction</h2>

            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="title">Title</label>
                <input
                  type="text"
                  id="title"
                  name="title"
                  placeholder="e.g. Grocery Shopping"
                  value={formData.title}
                  onChange={handleInputChange}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="amount">Amount (₹)</label>
                <input
                  type="number"
                  id="amount"
                  name="amount"
                  placeholder="Enter amount"
                  value={formData.amount}
                  onChange={handleInputChange}
                  min="0.01"
                  step="0.01"
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="type">Transaction Type</label>
                <select
                  id="type"
                  name="type"
                  value={formData.type}
                  onChange={handleInputChange}
                >
                  <option value="expense">Expense</option>
                  <option value="income">Income</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="category">Category</label>
                <input
                  type="text"
                  id="category"
                  name="category"
                  placeholder="e.g. Food, Salary, Bills"
                  value={formData.category}
                  onChange={handleInputChange}
                  required
                />
              </div>

              <div className="form-actions">
                <button type="submit" disabled={isSubmitting}>
                  {isSubmitting
                    ? 'Saving...'
                    : editingId !== null
                      ? 'Save Changes'
                      : 'Add Transaction'}
                </button>

                {editingId !== null && (
                  <button
                    type="button"
                    className="cancel-edit-button"
                    onClick={handleCancelEdit}
                  >
                    Cancel Edit
                  </button>
                )}
              </div>
            </form>
          </div>

          <div className="recent-transactions">
            <div className="section-heading">
              <h2>Recent Transactions</h2>
              <a href="#">View all</a>
            </div>

            <div className="transaction-search">
  <input
    type="text"
    placeholder="Search transactions by title or category..."
    value={searchTerm}
    onChange={(event) => setSearchTerm(event.target.value)}
  />
</div>


<div className="filter-controls">

  <div className="transaction-filter">
    <label htmlFor="typeFilter">Transaction Type</label>

    <select
      id="typeFilter"
      value={typeFilter}
      onChange={(event) => setTypeFilter(event.target.value)}
    >
      <option value="all">All Transactions</option>
      <option value="income">Income Only</option>
      <option value="expense">Expenses Only</option>
    </select>
  </div>

  <div className="date-filter">
    <div>
      <label htmlFor="startDate">From</label>
      <input
        type="date"
        id="startDate"
        value={startDate}
        max={endDate || undefined}
        onChange={(event) => setStartDate(event.target.value)}
      />
    </div>

    <div>
      <label htmlFor="endDate">To</label>
      <input
        type="date"
        id="endDate"
        value={endDate}
        min={startDate || undefined}
        onChange={(event) => setEndDate(event.target.value)}
      />
    </div>
  </div>

  <button
    type="button"
    className="clear-filters-button"
    onClick={() => {
      setSearchTerm('')
      setTypeFilter('all')
      setStartDate('')
      setEndDate('')
    }}
  >
    Clear Filters
  </button>

</div>

            <div className="transaction-list">
              {filteredTransactions.map((transaction) => (
                <div
                  className="transaction-item"
                  key={transaction.id}
                >
                  <div className="transaction-info">
                    <h3>{transaction.title}</h3>

                    <p>
                      {transaction.category} ·{' '}
                      {new Date(
                        transaction.transaction_date
                      ).toLocaleDateString('en-IN', {
                        day: 'numeric',
                        month: 'short',
                        year: 'numeric'
                      })}
                    </p>
                  </div>

                  <span
                    className={
                      transaction.type === 'income'
                        ? 'income-amount'
                        : 'expense-amount'
                    }
                  >
                    {transaction.type === 'income' ? '+' : '-'}
                    {Number(transaction.amount).toLocaleString(
                      'en-IN',
                      {
                        style: 'currency',
                        currency: 'INR'
                      }
                    )}
                  </span>

                  <button
                    type="button"
                    onClick={() => handleEdit(transaction)}
                  >
                    Edit
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(transaction.id)}
                  >
                    Delete
                  </button>
                </div>
              ))}

              {filteredTransactions.length === 0 && (
  <p>
    {searchTerm
      ? 'No matching transactions found.'
      : 'No transactions found.'}
  </p>
)}
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
