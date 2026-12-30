const menu = document.querySelector('#menu')
const toggle = document.querySelector('.toggle')
function setMenu(open) {
  menu.classList.toggle('open', open)
  toggle.setAttribute('aria-expanded', open)
  toggle.textContent = open ? '×' : '☰'
}
toggle.onclick = () => setMenu(!menu.classList.contains('open'))
document.addEventListener('click', e => { if (!e.target.closest('.topbar')) setMenu(false) })
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu.classList.contains('open')) {
    setMenu(false)
    toggle.focus()
  }
})
document.querySelectorAll('[data-panel]').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('[data-panel]').forEach(item => {
      item.setAttribute('aria-pressed', btn === item)
      document.getElementById(item.dataset.panel).hidden = btn !== item
    })
  }
})
for (const group of document.querySelectorAll('.tab-group')) {
  const tabs = [...group.querySelectorAll('.tab-btn')]
  const list = group.querySelector('.tabs')
  list.setAttribute('role', 'tablist')
  list.setAttribute('aria-label', document.querySelector('main h1').textContent)
  function activate(current) {
    for (const tab of tabs) {
      const active = tab === current
      tab.tabIndex = active ? 0 : -1
      tab.classList.toggle('active', active)
      tab.setAttribute('aria-selected', active)
      document.getElementById(tab.dataset.tab).classList.toggle('active', active)
    }
  }
  tabs.forEach((tab, i) => {
    const panel = document.getElementById(tab.dataset.tab)
    tab.id = panel.id + '-tab'
    tab.setAttribute('role', 'tab')
    tab.setAttribute('aria-controls', panel.id)
    panel.setAttribute('role', 'tabpanel')
    panel.setAttribute('aria-labelledby', tab.id)
    panel.tabIndex = 0
    tab.onclick = () => activate(tab)
    tab.onkeydown = e => {
      const index = {ArrowLeft:i-1, ArrowRight:i+1, Home:0, End:tabs.length-1}[e.key]
      if (index === undefined) return
      e.preventDefault()
      const next = tabs[(index + tabs.length) % tabs.length]
      activate(next)
      next.focus()
    }
  })
  activate(group.querySelector('.tab-btn.active') || tabs[0])
}
const dialog = document.querySelector('#zoom')
function enlarge(img) {
  const full = dialog.querySelector('img')
  full.src = img.src
  full.alt = img.alt
  dialog.setAttribute('aria-label', img.alt)
  dialog.showModal()
  dialog.querySelector('button').focus()
}
dialog.onclick = () => dialog.close()
document.querySelectorAll('.page-screenshot img,.demo img,.portal img').forEach(img => {
  img.tabIndex = 0
  img.setAttribute('role','button')
  img.onclick = () => enlarge(img)
  img.onkeydown = e => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      enlarge(img)
    }
  }
})
const expand = document.querySelector('.enlarge')
if (expand) expand.onclick = () => enlarge(document.querySelector('.demo:not([hidden]) img'))
const languages = document.querySelector('.languages')
// An explicit choice also counts when the session starts on a deep link.
languages.addEventListener('click', e => {
  if (!e.target.closest('a[hreflang]')) return
  try {
    sessionStorage.setItem('wg-language-checked', '1')
  } catch {
    // Language links still work without storage.
  }
})
languages.addEventListener('toggle', () => { if (languages.open) setMenu(false) })
document.addEventListener('click', e => { if (!languages.contains(e.target)) languages.open = false })
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && languages.open) {
    languages.open = false
    languages.querySelector('summary').focus()
  }
})

function enableCopy(button, code) {
  const labels = document.body.dataset
  let timer
  button.textContent = labels.copy
  button.setAttribute('aria-live', 'polite')
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(code.textContent)
      button.textContent = labels.copied + ' ✓'
    } catch {
      getSelection().selectAllChildren(code)
      button.textContent = labels.selected
    }
    clearTimeout(timer)
    timer = setTimeout(() => { button.textContent = labels.copy }, 1800)
  }
}
const quickCopy = document.querySelector('.terminal .copy')
if (quickCopy) enableCopy(quickCopy, document.querySelector('.terminal code'))
for (const pre of document.querySelectorAll('.prose pre, .page-content pre')) {
  const code = pre.querySelector('code')
  if (!code) continue
  const wrapper = document.createElement('div')
  wrapper.className = 'code-wrap'
  const bar = document.createElement('div')
  const copy = document.createElement('button')
  bar.textContent = (code.dataset.lang || '').toUpperCase()
  enableCopy(copy, code)
  bar.append(copy)
  pre.before(wrapper)
  wrapper.append(bar, pre)
}

;
;(() => {
  const dialog = document.getElementById('doc-search')
  const input = dialog.querySelector('input')
  const results = dialog.querySelector('.results')
  const normalize = s => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')
  let entries, selected = 0

  function highlight(element, value, terms) {
    const text = normalize(value)
    let start = 0
    while (start < value.length) {
      const next = terms.map(term => ({term, pos:text.indexOf(term, start)}))
        .filter(hit => hit.pos !== -1).sort((a,b) => a.pos - b.pos)[0]
      if (!next) break
      element.append(value.slice(start, next.pos))
      const mark = document.createElement('mark')
      start = next.pos + next.term.length
      mark.textContent = value.slice(next.pos, start)
      element.append(mark)
    }
    element.append(value.slice(start))
  }

  function select(i) {
    if (!results.children.length) return
    results.children[selected]?.classList.remove('active')
    selected = (i + results.children.length) % results.children.length
    const item = results.children[selected]
    item.classList.add('active')
    item.scrollIntoView({block:'nearest',behavior:'instant'})
  }

  function render() {
    if (!entries) return
    const query = normalize(input.value.trim())
    const terms = query.split(/\s+/).filter(Boolean)
    const matches = []
    for (const page of entries) {
      if (!terms.every(t => page.search.includes(t))) continue
      const heading = query && page.headings.find(h => normalize(h.title).includes(query))
      const score = (page.name === query ? 100 : page.name.includes(query) ? 60 : 0)
        + (heading ? 40 : 0) + terms.filter(t => page.name.includes(t)).length
      matches.push({page,score,heading})
    }
    results.replaceChildren()
    for (const {page,heading} of matches.sort((a,b) => b.score - a.score)) {
      const a = document.createElement('a')
      a.href = page.url + (heading && !page.name.includes(query) ? '#' + heading.id : '')
      const category = document.createElement('small')
      category.textContent = page.category
      const title = document.createElement('strong')
      highlight(title,page.title + (a.hash ? ' › ' + heading.title : ''),terms)
      a.append(category,title)
      if (query) {
        const excerpt = document.createElement('p')
        const index = Math.max(0,normalize(page.text).indexOf(terms[0]) - 48)
        highlight(excerpt,(index ? '…' : '') + page.text.slice(index,index+145) + '…',terms)
        a.append(excerpt)
      }
      a.onclick = () => dialog.close()
      results.append(a)
    }
    if (!matches.length) results.textContent = dialog.dataset.empty
    select(0)
  }

  async function openSearch() {
    if (dialog.open) return
    setMenu(false)
    languages.open = false
    dialog.showModal()
    input.focus()
    input.select()
    if (!entries) {
      try {
        const response = await fetch(dialog.dataset.url)
        if (!response.ok) throw Error(response.status)
        entries = (await response.json()).map(page => ({
          ...page, name:normalize(page.title),
          search:normalize([page.category,page.title,page.text].join(' '))
        }))
      } catch {
        results.textContent = dialog.dataset.error
        return
      }
    }
    render()
  }
  input.oninput = render
  input.onkeydown = e => {
    if (e.key === 'Enter') results.children[selected]?.click()
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault()
      select(selected + (e.key === 'ArrowDown' ? 1 : -1))
    }
  }
  dialog.querySelector('button').onclick = () => dialog.close()
  dialog.onclick = e => { if (e.target === dialog) dialog.close() }
  for (const button of document.querySelectorAll('.open-search, .header-search')) {
    button.onclick = openSearch
    if (button.querySelector("kbd") && /Mac|iPhone|iPad/.test(navigator.platform)) button.querySelector('kbd').textContent = '⌘ K'
  }
  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault()
      openSearch()
    }
  })
})()

;
;(() => {
  const manual = document.querySelector('.manual')
  const chapters = manual.querySelector('.chapters')
  const toggle = manual.querySelector('[aria-controls="chapters"]')
  if (toggle) {
    toggle.onclick = () => toggle.setAttribute('aria-expanded', chapters.classList.toggle('expanded'))
    const current = chapters.querySelector('[aria-current]')
    if (current && current.offsetTop > chapters.clientHeight - 80) {
      chapters.scrollTop = current.offsetTop - chapters.clientHeight / 2
    }
  }

  for (const table of manual.querySelectorAll('table')) {
    const wrapper = document.createElement('div')
    wrapper.className = 'doc-table'
    table.before(wrapper)
    wrapper.append(table)
    if (wrapper.scrollWidth > wrapper.clientWidth) wrapper.tabIndex = 0
  }
  for (const code of manual.querySelectorAll('.prose :not(pre) > code')) {
    if (/^(GET|POST|PUT|DELETE)$/.test(code.textContent)) code.dataset.method = code.textContent
  }
  const toc = manual.querySelector('.manual-toc')
  const links = Array.from(manual.querySelectorAll('.manual-toc a'), a => ({
    a, heading: document.getElementById(decodeURIComponent(a.hash.slice(1)))
  })).filter(item => item.heading)
  if (links.length) {
    let active, pending = false
    function followHeading() {
      pending = false
      const item = links.findLast(x => x.heading.getBoundingClientRect().top <= 116) || links[0]
      if (active === item.a) return
      active?.removeAttribute('aria-current')
      active = item.a
      active.setAttribute('aria-current', 'location')
      if (active.offsetTop < toc.scrollTop || active.offsetTop + active.offsetHeight > toc.scrollTop + toc.clientHeight) {
        toc.scrollTop = active.offsetTop - toc.clientHeight / 2
      }
    }
    window.addEventListener('scroll', () => {
      if (!pending) requestAnimationFrame(followHeading)
      pending = true
    }, {passive:true})
    followHeading()
  }
})()
