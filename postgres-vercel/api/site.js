const state = {
  customers: [],
  selectedCustomerId: null,
  dashboard: null,
  contactLog: null,
  reminders: null,
  activePage: "dashboard",
  activeCustomerTab: "profile",
  activeReminderTab: "all",
  customerDetailVisible: false,
  profileEditVisible: false,
  interactionComposerVisible: false,
  reminderComposerVisible: false,
  isCreatingCustomer: false,
  isDeletingCustomer: false,
  isCustomerMutationInFlight: false,
};

const BUILD_VERSION = "20260819c";

const elements = {
  pageSections: document.querySelectorAll(".page-section"),
  menuItems: document.querySelectorAll(".menu-item[data-page]"),
  pageRefreshButtons: document.querySelectorAll(".page-refresh-button[data-refresh-scope]"),
  customerList: document.querySelector("#customerList"),
  searchInput: document.querySelector("#searchInput"),
  quickSearch: document.querySelector("#quickSearch"),
  customerTableSearch: document.querySelector("#customerTableSearch"),
  customerStatusFilter: document.querySelector("#customerStatusFilter"),
  contactLogTypeFilter: document.querySelector("#contactLogTypeFilter"),
  reminderPageTabs: document.querySelectorAll(".reminder-page-tab[data-reminder-tab]"),
  customersListView: document.querySelector("#customersListView"),
  customerDetailView: document.querySelector("#customerDetailView"),
  customerDetailBackBtn: document.querySelector("#customerDetailBackBtn"),
  customerEditBtn: document.querySelector("#customerEditBtn"),
  customerDeleteBtn: document.querySelector("#customerDeleteBtn"),
  detailTabs: document.querySelectorAll(".detail-tab[data-customer-tab]"),
  customerTabProfile: document.querySelector("#customerTabProfile"),
  customerTabContactHistory: document.querySelector("#customerTabContactHistory"),
  customerTabReminders: document.querySelector("#customerTabReminders"),
  customerEditPanel: document.querySelector("#customerEditPanel"),
  logContactBtn: document.querySelector("#logContactBtn"),
  addReminderBtn: document.querySelector("#addReminderBtn"),
  customerForm: document.querySelector("#customerForm"),
  interactionForm: document.querySelector("#interactionForm"),
  taskForm: document.querySelector("#taskForm"),
  newCustomerBtn: document.querySelector("#newCustomerBtn"),
  addCustomerPageBtn: document.querySelector("#addCustomerPageBtn"),
  customerTableBody: document.querySelector("#customerTableBody"),
  detailCustomerName: document.querySelector("#detailCustomerName"),
  detailCustomerStatusBadge: document.querySelector("#detailCustomerStatusBadge"),
  detailCustomerCompany: document.querySelector("#detailCustomerCompany"),
  detailInteractionCount: document.querySelector("#detailInteractionCount"),
  detailReminderCount: document.querySelector("#detailReminderCount"),
  profileEmail: document.querySelector("#profileEmail"),
  profilePhone: document.querySelector("#profilePhone"),
  profileCompany: document.querySelector("#profileCompany"),
  profileSegment: document.querySelector("#profileSegment"),
  profileNotes: document.querySelector("#profileNotes"),
  timeline: document.querySelector("#timeline"),
  taskList: document.querySelector("#taskList"),
  contactLogFeed: document.querySelector("#contactLogFeed"),
  recentInteractions: document.querySelector("#recentInteractions"),
  segmentReport: document.querySelector("#segmentReport"),
  statusReport: document.querySelector("#statusReport"),
  alerts: document.querySelector("#alerts"),
  upcomingReminders: document.querySelector("#upcomingReminders"),
  remindersPageList: document.querySelector("#remindersPageList"),
  serverTime: document.querySelector("#serverTime"),
  totalCustomers: document.querySelector("#totalCustomers"),
  activeCustomers: document.querySelector("#activeCustomers"),
  prospectsCount: document.querySelector("#prospectsCount"),
  overdueTasks: document.querySelector("#overdueTasks"),
  followUpSoon: document.querySelector("#followUpSoon"),
  pendingTasks: document.querySelector("#pendingTasks"),
  completedTasks: document.querySelector("#completedTasks"),
  interactionLast7Days: document.querySelector("#interactionLast7Days"),
  interactionLast24h: document.querySelector("#interactionLast24h"),
  notificationCount: document.querySelector("#notificationCount"),
  notificationCountInline: document.querySelector("#notificationCountInline"),
  buildVersion: document.querySelector("#buildVersion"),
  toastStack: document.querySelector("#toastStack"),
  emptyStateTemplate: document.querySelector("#emptyStateTemplate"),
};

function showToast(title, copy = "", tone = "success") {
  if (!elements.toastStack) return;
  const toast = document.createElement("div");
  toast.className = `toast ${tone}`;
  toast.innerHTML = `
    <div class="toast-title">${title}</div>
    ${copy ? `<div class="toast-copy">${copy}</div>` : ""}
  `;
  elements.toastStack.appendChild(toast);
  window.setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(-8px)";
  }, 2400);
  window.setTimeout(() => {
    toast.remove();
  }, 2700);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({ error: "Request failed" }));
    throw new Error(payload.error || "Request failed");
  }

  return response.json();
}

function toDateTimeLocal(value) {
  if (!value) return "";
  return value.slice(0, 16);
}

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleString("th-TH", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function getPriorityClass(priority) {
  return String(priority || "").replace(/\s+/g, "-");
}

function getInteractionChannelMeta(channel) {
  const normalized = String(channel || "").trim().toLowerCase();
  if (normalized === "โทรศัพท์") {
    return { icon: "☎", tone: "phone", label: "Phone / โทรศัพท์" };
  }
  if (normalized === "อีเมล") {
    return { icon: "✉", tone: "email", label: "Email / อีเมล" };
  }
  if (normalized === "line" || normalized === "ไลน์") {
    return { icon: "💬", tone: "line", label: "LINE / ไลน์" };
  }
  if (normalized === "วิดีโอคอล") {
    return { icon: "◉", tone: "video", label: "Video Call / วิดีโอคอล" };
  }
  if (normalized === "ประชุม") {
    return { icon: "◧", tone: "meeting", label: "Meeting / ประชุม" };
  }
  if (normalized === "บันทึก" || normalized === "อื่น ๆ" || normalized === "อื่นๆ" || normalized === "note") {
    return { icon: "•", tone: "note", label: "Note / บันทึก" };
  }
  return { icon: "•", tone: "note", label: channel || "Note / บันทึก" };
}

function getContactLogTypeLabel(type) {
  if (type === "calls") return "Phone / โทรศัพท์";
  if (type === "emails") return "Email / อีเมล";
  if (type === "meetings") return "Meeting / ประชุม";
  if (type === "notes") return "Note / บันทึก";
  return "All Types / ทุกประเภท";
}

function getReminderStatusMeta(task) {
  const isDone = task.status === "done";
  const isOverdue = !isDone && new Date(task.due_at).getTime() < Date.now();
  const dueLabel = isDone ? "Completed" : isOverdue ? "Overdue" : "Due";
  const dueTone = isDone ? "completed" : isOverdue ? "overdue" : "scheduled";
  return { isDone, isOverdue, dueLabel, dueTone };
}

function getCompletedCopy(task) {
  if (task.completed_at) {
    return `รับทราบและดำเนินการเมื่อ ${formatDate(task.completed_at)}`;
  }
  return "ดำเนินการเสร็จแล้ว แต่ไม่ทราบเวลาที่เสร็จสิ้น";
}

function getReminderDateCopy(task, statusMeta) {
  if (!statusMeta.isDone) {
    return `${statusMeta.dueLabel}: ${formatDate(task.due_at)}`;
  }
  return task.completed_at ? `Completed: ${formatDate(task.completed_at)}` : "Completed: ไม่ทราบเวลาที่เสร็จสิ้น";
}

function getFilteredReminders() {
  const items = [...(state.reminders?.items || [])];
  if (state.activeReminderTab === "completed") {
    return items.filter((task) => task.status === "done");
  }
  if (state.activeReminderTab === "pending") {
    return items.filter((task) => task.status === "pending" && new Date(task.due_at).getTime() >= Date.now());
  }
  return items.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime());
}

function setActiveReminderTab(tab) {
  const allowedTabs = new Set(["pending", "completed", "all"]);
  state.activeReminderTab = allowedTabs.has(tab) ? tab : "all";
  elements.reminderPageTabs.forEach((item) => {
    item.classList.toggle("active", item.dataset.reminderTab === state.activeReminderTab);
  });
  renderRemindersPage();
}

function getSearchKeyword() {
  return [elements.searchInput.value, elements.quickSearch.value]
    .map((value) => value.trim().toLowerCase())
    .find(Boolean) || "";
}

function getCustomerLifecycleStatus(customer) {
  const status = String(customer.status || "").trim();
  if (status === "ลูกค้าประจำ") return "active";
  if (status === "เสี่ยงหลุด") return "inactive";
  if (status === "ยกเลิก" || status === "churned" || status === "Churned") return "churned";
  return "prospect";
}

function getCustomerLifecycleLabel(customer) {
  const lifecycle = getCustomerLifecycleStatus(customer);
  return lifecycle.charAt(0).toUpperCase() + lifecycle.slice(1);
}

function getCustomerTableKeyword() {
  const localKeyword = (elements.customerTableSearch?.value || "").trim().toLowerCase();
  return localKeyword || getSearchKeyword();
}

function customerMatchesKeyword(customer, keyword) {
  if (!keyword) return true;
  return [customer.name, customer.company, customer.email, customer.phone]
    .filter(Boolean)
    .some((value) => String(value).toLowerCase().includes(keyword));
}

function getFilteredCustomers() {
  const keyword = getCustomerTableKeyword();
  const statusFilter = elements.customerStatusFilter?.value || "all";
  return state.customers.filter((customer) => {
    const matchesKeyword = customerMatchesKeyword(customer, keyword);
    const lifecycle = getCustomerLifecycleStatus(customer);
    const matchesStatus = statusFilter === "all" || lifecycle === statusFilter;
    return matchesKeyword && matchesStatus;
  });
}

function setActivePage(page, options = {}) {
  const allowedPages = new Set(["dashboard", "customers", "customer-detail", "contact-log", "reminders"]);
  const nextPage = allowedPages.has(page) ? page : "dashboard";
  const { customerId = null, updateHash = true } = options;
  const resolvedCustomerId =
    nextPage === "customer-detail" && !state.isCreatingCustomer ? customerId || state.selectedCustomerId : customerId;
  if (nextPage !== "customer-detail") {
    state.customerDetailVisible = false;
  }
  state.activePage = nextPage;
  elements.pageSections.forEach((section) => {
    section.classList.toggle("hidden", section.id !== `page-${nextPage}`);
  });
  elements.menuItems.forEach((item) => {
    const isCustomersContext = nextPage === "customer-detail" && item.dataset.page === "customers";
    item.classList.toggle("active", item.dataset.page === nextPage || isCustomersContext);
  });
  if (updateHash) {
    window.location.hash =
      nextPage === "customer-detail" && resolvedCustomerId ? `${nextPage}/${resolvedCustomerId}` : nextPage;
  }
}

function toggleCustomerDetailView(visible) {
  state.customerDetailVisible = visible;
  if (visible) {
    setActivePage("customer-detail", { customerId: state.selectedCustomerId });
  } else if (state.activePage === "customer-detail") {
    setActivePage("customers");
  }
}

function setActiveCustomerTab(tab) {
  const allowedTabs = new Set(["profile", "contact-history", "reminders"]);
  state.activeCustomerTab = allowedTabs.has(tab) ? tab : "profile";
  elements.detailTabs.forEach((item) => {
    item.classList.toggle("active", item.dataset.customerTab === state.activeCustomerTab);
  });
  elements.customerTabProfile?.classList.toggle("hidden", state.activeCustomerTab !== "profile");
  elements.customerTabContactHistory?.classList.toggle("hidden", state.activeCustomerTab !== "contact-history");
  elements.customerTabReminders?.classList.toggle("hidden", state.activeCustomerTab !== "reminders");
}

async function openCustomerDetail(customerId) {
  state.isCreatingCustomer = false;
  state.selectedCustomerId = Number(customerId);
  state.customerDetailVisible = true;
  state.profileEditVisible = false;
  state.interactionComposerVisible = false;
  state.reminderComposerVisible = false;
  state.activeCustomerTab = "profile";
  renderCustomers();
  setActivePage("customer-detail", { customerId: Number(customerId) });
  await loadSelectedCustomer();
}

function parseHashRoute() {
  const raw = window.location.hash.replace(/^#/, "").trim();
  if (!raw) {
    return { page: "dashboard", customerId: null };
  }
  const [page, customerId] = raw.split("/");
  return {
    page: page || "dashboard",
    customerId: customerId ? Number(customerId) : null,
  };
}

function renderCustomers() {
  const keyword = getSearchKeyword();
  const filtered = state.customers.filter((customer) => customerMatchesKeyword(customer, keyword));

  elements.customerList.innerHTML = filtered.length
    ? filtered
        .map(
          (customer) => `
            <button
              class="customer-item ${customer.id === state.selectedCustomerId ? "active" : ""}"
              data-id="${customer.id}"
              type="button"
              onclick="window.crmActions?.openCustomerDetail(${customer.id})"
            >
              <strong>${customer.name}</strong>
              <div>${customer.company}</div>
              <div class="meta-row">
                <span>${customer.status}</span>
                <span>${customer.segment}</span>
              </div>
              <div class="meta-row">
                <span>นัดถัดไป ${formatDate(customer.next_follow_up_at)}</span>
              </div>
            </button>
          `
        )
        .join("")
    : '<div class="empty-state">ไม่พบข้อมูลลูกค้าที่ตรงกับคำค้นหา</div>';

  renderCustomerTable();
}

function renderCustomerTable() {
  if (!elements.customerTableBody) return;
  const filtered = getFilteredCustomers();
  elements.customerTableBody.innerHTML = filtered.length
    ? filtered
        .map(
          (customer) => `
            <tr class="customer-table-row ${customer.id === state.selectedCustomerId ? "selected" : ""}" data-id="${customer.id}">
              <td>
                <strong>${customer.name}</strong>
              </td>
              <td>
                <div class="contact-cell">
                  <span>${customer.email || "-"}</span>
                  <span>${customer.phone || "-"}</span>
                </div>
              </td>
              <td>${customer.company || "-"}</td>
              <td>
                <span class="status-pill ${getCustomerLifecycleStatus(customer)}">${getCustomerLifecycleLabel(customer)}</span>
              </td>
              <td>${formatDate(customer.last_contact_at)}</td>
            </tr>
          `
        )
        .join("")
    : '<tr><td colspan="5" class="customer-table-empty">ไม่พบข้อมูลลูกค้าตามตัวกรองที่เลือก</td></tr>';
}

function renderCustomerDetailLayout(customer) {
  if (!customer) {
    elements.detailInteractionCount.textContent = "0";
    elements.detailReminderCount.textContent = "0";
    if (state.isCreatingCustomer) {
      elements.customerEditPanel.classList.remove("hidden");
      elements.interactionForm.classList.add("hidden");
      elements.taskForm.classList.add("hidden");
      setActiveCustomerTab("profile");
      return;
    }
    toggleCustomerDetailView(false);
    return;
  }

  if (state.customerDetailVisible && state.activePage === "customer-detail") {
    setActivePage("customer-detail");
  }
  elements.detailCustomerName.textContent = customer.name || "-";
  elements.detailCustomerCompany.textContent = customer.company || "-";
  elements.detailCustomerStatusBadge.textContent = getCustomerLifecycleLabel(customer);
  elements.detailCustomerStatusBadge.className = `status-pill ${getCustomerLifecycleStatus(customer)}`;
  elements.detailInteractionCount.textContent = customer.interactions.length;
  elements.detailReminderCount.textContent = customer.tasks.filter((task) => task.status === "pending").length;
  elements.profileEmail.textContent = customer.email || "-";
  elements.profilePhone.textContent = customer.phone || "-";
  elements.profileCompany.textContent = customer.company || "-";
  elements.profileSegment.textContent = customer.segment || "-";
  elements.profileNotes.textContent = customer.notes || "ไม่มีหมายเหตุเพิ่มเติม";
  elements.customerEditPanel.classList.toggle("hidden", !state.profileEditVisible);
  elements.interactionForm.classList.toggle("hidden", !state.interactionComposerVisible);
  elements.taskForm.classList.toggle("hidden", !state.reminderComposerVisible);
  setActiveCustomerTab(state.activeCustomerTab);
}

function renderDashboard() {
  const dashboard = state.dashboard;
  if (!dashboard) return;

  elements.totalCustomers.textContent = dashboard.stats.total_customers || 0;
  elements.activeCustomers.textContent = dashboard.stats.active_customers || 0;
  elements.prospectsCount.textContent = dashboard.stats.prospects || 0;
  elements.overdueTasks.textContent = dashboard.taskSummary.overdue_tasks || 0;
  elements.followUpSoon.textContent = dashboard.stats.follow_up_soon || 0;
  elements.pendingTasks.textContent = dashboard.taskSummary.pending_tasks || 0;
  elements.completedTasks.textContent = dashboard.taskSummary.completed_tasks || 0;
  elements.interactionLast7Days.textContent = dashboard.interactionSummary.last_7_days || 0;
  elements.interactionLast24h.textContent = dashboard.interactionSummary.last_24_hours || 0;
  elements.notificationCount.textContent = dashboard.taskSummary.overdue_tasks || 0;
  elements.notificationCountInline.textContent = dashboard.taskSummary.overdue_tasks || 0;
  elements.serverTime.textContent = `อัปเดตล่าสุด ${formatDate(dashboard.serverTime)}`;

  elements.alerts.innerHTML = dashboard.alerts.length
    ? dashboard.alerts
        .slice(0, 4)
        .map((alert) => {
          const isOverdue = new Date(alert.due_at).getTime() < Date.now();
          return `
            <article class="alert-banner ${isOverdue ? "overdue" : ""}">
              <span class="alert-label">${alert.priority}</span>
              <strong>${alert.title}</strong>
              <div>${alert.customer_name}</div>
              <p>${isOverdue ? "เกินกำหนดแล้ว" : "ครบกำหนด"} ${formatDate(alert.due_at)}</p>
            </article>
          `;
        })
        .join("")
    : '<div class="empty-state">ยังไม่มีการแจ้งเตือนสำคัญในตอนนี้</div>';

  elements.segmentReport.innerHTML = dashboard.segments.length
    ? dashboard.segments
        .map(
          (segment) => `
            <div class="report-item">
              <strong>${segment.segment}</strong>
              <span>${segment.total} ราย</span>
            </div>
          `
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีข้อมูลกลุ่มลูกค้า</div>';

  elements.statusReport.innerHTML = dashboard.statusBreakdown.length
    ? dashboard.statusBreakdown
        .map(
          (status) => `
            <div class="report-item">
              <strong>${status.status}</strong>
              <span>${status.total} ราย</span>
            </div>
          `
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีข้อมูลสถานะลูกค้า</div>';

  elements.recentInteractions.innerHTML = dashboard.recentInteractions.length
    ? dashboard.recentInteractions
        .map(
          (item) => `
            <article class="activity-item">
              <div class="activity-content">
                <strong>${item.summary}</strong>
                <span>${item.customer_name} • ${item.company}</span>
              </div>
              <div class="activity-meta">
                <span>${item.channel}</span>
                <span>${formatDate(item.contact_at)}</span>
              </div>
            </article>
          `
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีประวัติการติดต่อล่าสุด</div>';

  elements.upcomingReminders.innerHTML = dashboard.upcomingReminders.length
    ? dashboard.upcomingReminders
        .map(
          (task) => `
            <article class="reminder-item ${task.urgency}">
              <div class="reminder-main">
                <strong>${task.title}</strong>
                <span>For: ${task.customer_name}</span>
                <p>${task.company}</p>
              </div>
              <div class="reminder-side">
                <span class="priority-chip ${getPriorityClass(task.priority)}">${task.priority}</span>
                <span class="due-copy">${task.urgency === "overdue" ? "Overdue" : "Due"}: ${formatDate(task.due_at)}</span>
              </div>
            </article>
          `
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีงานติดตามที่ต้องแสดง</div>';
}

function renderRemindersPage() {
  if (!elements.remindersPageList) return;
  const reminders = getFilteredReminders();
  if (!state.reminders) {
    elements.remindersPageList.innerHTML = '<div class="empty-state">กำลังโหลดรายการแจ้งเตือน...</div>';
    return;
  }

  elements.remindersPageList.innerHTML = reminders.length
    ? reminders
        .map((task) => {
          const statusMeta = getReminderStatusMeta(task);
          const completedCopy = statusMeta.isDone ? getCompletedCopy(task) : "";
          return `
            <article class="reminder-feed-item ${statusMeta.isDone ? "completed" : ""}">
              <button
                class="reminder-check ${statusMeta.isDone ? "done" : ""}"
                data-reminder-complete-id="${task.id}"
                type="button"
                ${statusMeta.isDone ? "disabled" : ""}
                aria-label="${statusMeta.isDone ? "ดำเนินการเสร็จสิ้นแล้ว" : "ทำเครื่องหมายว่าเสร็จสิ้น"}"
              >
                <span aria-hidden="true">✓</span>
              </button>
              <div class="reminder-feed-main">
                <strong class="reminder-feed-title">${task.title}</strong>
                <div class="reminder-feed-customer">For <span>${task.customer_name}</span></div>
                <p class="reminder-feed-company">${task.company || ""}</p>
                ${completedCopy ? `<div class="reminder-completed-at">${completedCopy}</div>` : ""}
              </div>
              <div class="reminder-feed-side">
                <span class="priority-chip ${getPriorityClass(task.priority)}">${task.priority}</span>
                <span class="reminder-date-pill ${statusMeta.dueTone}">
                  ${getReminderDateCopy(task, statusMeta)}
                </span>
              </div>
            </article>
          `;
        })
        .join("")
    : '<div class="empty-state">ไม่มีรายการสำหรับแท็บนี้</div>';
}

function renderContactLogFeed() {
  if (!elements.contactLogFeed) return;
  const payload = state.contactLog;
  if (!payload) {
    elements.contactLogFeed.innerHTML = '<div class="empty-state">กำลังโหลดประวัติการติดต่อ...</div>';
    return;
  }

  elements.contactLogFeed.innerHTML = payload.items.length
    ? payload.items
        .map((item) => {
          const channelMeta = getInteractionChannelMeta(item.channel);
          return `
            <article class="contact-log-item">
              <div class="contact-log-icon ${channelMeta.tone}">
                <span aria-hidden="true">${channelMeta.icon}</span>
              </div>
              <div class="contact-log-main">
                <div class="contact-log-head">
                  <div>
                    <strong>${item.summary}</strong>
                    <div class="contact-log-subtitle">With <span>${item.customer_name}</span></div>
                  </div>
                  <span class="contact-log-time">${formatDate(item.contact_at)}</span>
                </div>
                <div class="timeline-channel ${channelMeta.tone}">${channelMeta.label}</div>
                <div class="contact-log-body">${item.outcome}</div>
              </div>
            </article>
          `;
        })
        .join("")
    : `<div class="empty-state">ไม่พบประวัติการติดต่อสำหรับตัวกรอง ${getContactLogTypeLabel(payload.type)}</div>`;
}

function renderCustomerDetail(customer) {
  if (!customer) {
    elements.customerForm.reset();
    elements.timeline.replaceChildren(elements.emptyStateTemplate.content.cloneNode(true));
    elements.taskList.replaceChildren(elements.emptyStateTemplate.content.cloneNode(true));
    renderCustomerDetailLayout(null);
    return;
  }

  document.querySelector("#customerId").value = customer.id;
  document.querySelector("#name").value = customer.name || "";
  document.querySelector("#company").value = customer.company || "";
  document.querySelector("#email").value = customer.email || "";
  document.querySelector("#phone").value = customer.phone || "";
  document.querySelector("#status").value = customer.status || "ลูกค้าใหม่";
  document.querySelector("#segment").value = customer.segment || "SMB";
  document.querySelector("#lastContact").value = toDateTimeLocal(customer.last_contact_at);
  document.querySelector("#nextFollowUp").value = toDateTimeLocal(customer.next_follow_up_at);
  document.querySelector("#notes").value = customer.notes || "";
  renderCustomerDetailLayout(customer);

  elements.timeline.innerHTML = customer.interactions.length
    ? customer.interactions
        .map(
          (interaction) => {
            const channelMeta = getInteractionChannelMeta(interaction.channel);
            return `
            <article class="timeline-item timeline-detail-item">
              <div class="timeline-dot ${channelMeta.tone}">
                <span class="timeline-dot-icon" aria-hidden="true">${channelMeta.icon}</span>
              </div>
              <div class="timeline-card">
                <div class="timeline-card-head">
                  <strong>${interaction.summary}</strong>
                  <span class="timeline-time">${formatDate(interaction.contact_at)}</span>
                </div>
                <div class="timeline-channel ${channelMeta.tone}">${channelMeta.label}</div>
                <p>${interaction.outcome}</p>
              </div>
            </article>
          `;
          }
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีประวัติการติดต่อของลูกค้ารายนี้</div>';

  elements.taskList.innerHTML = customer.tasks.length
    ? customer.tasks
        .map(
          (task) => {
            const statusMeta = getReminderStatusMeta(task);
            return `
            <article class="task-item reminder-detail-item ${task.status === "done" ? "done" : ""}">
              <button
                class="reminder-check ${statusMeta.isDone ? "done" : ""}"
                data-task-id="${task.id}"
                type="button"
                ${statusMeta.isDone ? "disabled" : ""}
                aria-label="${statusMeta.isDone ? "ดำเนินการเสร็จสิ้นแล้ว" : "ทำเครื่องหมายว่าเสร็จสิ้น"}"
              >
                <span aria-hidden="true">✓</span>
              </button>
              <div class="task-main">
                <strong class="${statusMeta.isDone ? "task-title-done" : ""}">${task.title}</strong>
                <p>${task.status === "done" ? getCompletedCopy(task) : "งานติดตามสำหรับลูกค้ารายนี้"}</p>
                <div class="meta-row">
                  <span class="due-copy ${statusMeta.dueTone}">${getReminderDateCopy(task, statusMeta)}</span>
                </div>
              </div>
              <span class="priority-chip ${getPriorityClass(task.priority)}">${task.priority}</span>
            </article>
          `;
          }
        )
        .join("")
    : '<div class="empty-state">ยังไม่มีงานติดตามสำหรับลูกค้ารายนี้</div>';
}

async function loadCustomers() {
  state.customers = await api("/api/customers");
  renderCustomers();
  if (!state.isCreatingCustomer && !state.selectedCustomerId && state.customers.length) {
    state.selectedCustomerId = state.customers[0].id;
  }
}

async function loadDashboard() {
  state.dashboard = await api("/api/dashboard");
  renderDashboard();
}

async function loadContactLog() {
  const type = elements.contactLogTypeFilter?.value || "all";
  state.contactLog = await api(`/api/interactions?type=${encodeURIComponent(type)}`);
  renderContactLogFeed();
}

async function loadReminders() {
  state.reminders = await api("/api/reminders");
  setActiveReminderTab(state.activeReminderTab);
}

async function loadSelectedCustomer() {
  if (state.isCreatingCustomer) {
    renderCustomerDetail(null);
    return;
  }
  if (!state.selectedCustomerId) {
    renderCustomerDetail(null);
    return;
  }
  try {
    const customer = await api(`/api/customers/${state.selectedCustomerId}`);
    renderCustomerDetail(customer);
  } catch (error) {
    state.selectedCustomerId = null;
    state.customerDetailVisible = false;
    renderCustomerDetail(null);
  }
}

async function refreshAll() {
  await Promise.all([loadCustomers(), loadDashboard(), loadContactLog(), loadReminders()]);
  await loadSelectedCustomer();
}

async function refreshByScope(scope = "all") {
  if (scope === "all") {
    await refreshAll();
    showToast("อัปเดตล่าสุดแล้ว", "ข้อมูลล่าสุดถูกโหลดเรียบร้อย", "info");
    return;
  }
  await refreshAll();
  showToast("อัปเดตล่าสุดแล้ว", "ข้อมูลล่าสุดถูกโหลดเรียบร้อย", "info");
}

function openCreateCustomerFlow() {
  state.isCreatingCustomer = true;
  state.selectedCustomerId = null;
  state.customerDetailVisible = false;
  state.profileEditVisible = true;
  state.interactionComposerVisible = false;
  state.reminderComposerVisible = false;
  state.activeCustomerTab = "profile";
  elements.customerForm.reset();
  document.querySelector("#customerId").value = "";
  renderCustomers();
  renderCustomerDetail(null);
  state.customerDetailVisible = true;
  setActivePage("customer-detail");
  elements.detailCustomerName.textContent = "กำลังเพิ่มลูกค้าใหม่";
  elements.detailCustomerCompany.textContent = "ยังไม่มีบริษัท";
  elements.detailCustomerStatusBadge.textContent = "Prospect";
  elements.detailCustomerStatusBadge.className = "status-pill prospect";
  elements.detailInteractionCount.textContent = "0";
  elements.detailReminderCount.textContent = "0";
  elements.profileEmail.textContent = "-";
  elements.profilePhone.textContent = "-";
  elements.profileCompany.textContent = "-";
  elements.profileSegment.textContent = "-";
  elements.profileNotes.textContent = "กรอกข้อมูลลูกค้าใหม่ที่นี่";
  setActiveCustomerTab("profile");
  elements.customerEditPanel.classList.remove("hidden");
}

function syncSearchInputs(event) {
  const source = event.target;
  const value = source.value;
  if (source === elements.searchInput && elements.quickSearch.value !== value) {
    elements.quickSearch.value = value;
  }
  if (source === elements.quickSearch && elements.searchInput.value !== value) {
    elements.searchInput.value = value;
  }
  renderCustomers();
}

elements.searchInput.addEventListener("input", syncSearchInputs);
elements.quickSearch.addEventListener("input", syncSearchInputs);
elements.customerTableSearch?.addEventListener("input", renderCustomerTable);
elements.customerStatusFilter?.addEventListener("change", renderCustomerTable);
elements.contactLogTypeFilter?.addEventListener("change", loadContactLog);
elements.pageRefreshButtons.forEach((button) => {
  button.addEventListener("click", async () => {
    await refreshByScope(button.dataset.refreshScope || "all");
  });
});
elements.reminderPageTabs.forEach((item) => {
  item.addEventListener("click", () => {
    setActiveReminderTab(item.dataset.reminderTab);
  });
});
elements.menuItems.forEach((item) => {
  item.addEventListener("click", () => {
    setActivePage(item.dataset.page);
  });
});

window.addEventListener("hashchange", async () => {
  const route = parseHashRoute();
  if (route.page === "customer-detail" && route.customerId) {
    state.selectedCustomerId = route.customerId;
    state.customerDetailVisible = true;
    state.profileEditVisible = false;
    state.interactionComposerVisible = false;
    state.reminderComposerVisible = false;
    state.activeCustomerTab = "profile";
    setActivePage("customer-detail", { updateHash: false });
    renderCustomers();
    await refreshAll();
    return;
  }
  setActivePage(route.page, { updateHash: false });
  await refreshAll();
});

document.addEventListener("keydown", (event) => {
  if (event.key === "/" && document.activeElement !== elements.quickSearch) {
    event.preventDefault();
    elements.quickSearch.focus();
  }
});

elements.customerList.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-id]");
  if (!target) return;
  await openCustomerDetail(target.dataset.id);
});

elements.customerTableBody?.addEventListener("click", async (event) => {
  const target = event.target.closest("[data-id]");
  if (!target) return;
  await openCustomerDetail(target.dataset.id);
});

elements.customerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const customerId = document.querySelector("#customerId").value;
  const payload = {
    name: document.querySelector("#name").value,
    company: document.querySelector("#company").value,
    email: document.querySelector("#email").value,
    phone: document.querySelector("#phone").value,
    status: document.querySelector("#status").value,
    segment: document.querySelector("#segment").value,
    last_contact_at: document.querySelector("#lastContact").value || null,
    next_follow_up_at: null,
    notes: document.querySelector("#notes").value,
  };

  state.isCustomerMutationInFlight = true;
  try {
    if (customerId) {
      await api(`/api/customers/${customerId}`, { method: "PUT", body: JSON.stringify(payload) });
      state.selectedCustomerId = Number(customerId);
      state.isCreatingCustomer = false;
      state.profileEditVisible = false;
      showToast("บันทึกแล้ว", "ข้อมูลลูกค้าถูกอัปเดตเรียบร้อย");
    } else {
      const created = await api("/api/customers", { method: "POST", body: JSON.stringify(payload) });
      state.selectedCustomerId = created.id;
      state.isCreatingCustomer = false;
      state.customerDetailVisible = true;
      state.profileEditVisible = false;
      showToast("บันทึกแล้ว", "เพิ่มข้อมูลลูกค้าใหม่เรียบร้อย");
    }
    await refreshAll();
  } finally {
    state.isCustomerMutationInFlight = false;
  }
});

elements.interactionForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!state.selectedCustomerId) {
    alert("กรุณาเลือกลูกค้าก่อนบันทึกการติดต่อ");
    return;
  }
  const payload = {
    channel: elements.interactionForm.querySelector("#interactionChannel").value,
    contact_at:
      elements.interactionForm.querySelector("#interactionAt").value || new Date().toISOString().slice(0, 16),
    summary: elements.interactionForm.querySelector("#interactionSummary").value,
    outcome: elements.interactionForm.querySelector("#interactionOutcome").value,
  };
  await api(`/api/customers/${state.selectedCustomerId}/interactions`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
  elements.interactionForm.reset();
  state.interactionComposerVisible = false;
  elements.interactionForm.querySelector("#interactionAt").value = new Date().toISOString().slice(0, 16);
  await refreshAll();
  showToast("บันทึกแล้ว", "เพิ่มประวัติการติดต่อเรียบร้อย");
});

elements.taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!state.selectedCustomerId) {
    alert("กรุณาเลือกลูกค้าก่อนสร้างการแจ้งเตือน");
    return;
  }
  const payload = {
    title: elements.taskForm.querySelector("#taskTitle").value,
    due_at: elements.taskForm.querySelector("#taskDueAt").value,
    priority: elements.taskForm.querySelector("#taskPriority").value,
  };
  await api(`/api/customers/${state.selectedCustomerId}/tasks`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
  elements.taskForm.reset();
  state.reminderComposerVisible = false;
  elements.taskForm.querySelector("#taskDueAt").value = new Date(Date.now() + 3 * 60 * 60 * 1000)
    .toISOString()
    .slice(0, 16);
  await refreshAll();
  showToast("บันทึกแล้ว", "เพิ่มงานติดตามเรียบร้อย");
});

elements.taskList.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-task-id]");
  if (!button) return;
  await api(`/api/tasks/${button.dataset.taskId}`, {
    method: "PUT",
    body: JSON.stringify({ status: "done", completed_at: new Date().toISOString() }),
  });
  await refreshAll();
});

elements.remindersPageList?.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-reminder-complete-id]");
  if (!button || button.disabled) return;
  await api(`/api/tasks/${button.dataset.reminderCompleteId}`, {
    method: "PUT",
    body: JSON.stringify({ status: "done", completed_at: new Date().toISOString() }),
  });
  await refreshAll();
});

async function deleteSelectedCustomer() {
  if (!state.selectedCustomerId) return;
  const confirmed = window.confirm("ต้องการลบลูกค้ารายนี้พร้อมประวัติทั้งหมดใช่หรือไม่");
  if (!confirmed) return;
  state.isDeletingCustomer = true;
  state.isCustomerMutationInFlight = true;
  try {
    await api(`/api/customers/${state.selectedCustomerId}`, { method: "DELETE", body: JSON.stringify({}) });
    state.selectedCustomerId = null;
    state.isCreatingCustomer = false;
    state.customerDetailVisible = false;
    state.profileEditVisible = false;
    state.interactionComposerVisible = false;
    state.reminderComposerVisible = false;
    await refreshAll();
    setActivePage("customers");
    showToast("ลบแล้ว", "ข้อมูลลูกค้าถูกลบเรียบร้อย");
  } finally {
    state.isDeletingCustomer = false;
    state.isCustomerMutationInFlight = false;
  }
}

elements.customerDeleteBtn.addEventListener("click", deleteSelectedCustomer);

function closeCustomerDetail() {
  state.customerDetailVisible = false;
  state.profileEditVisible = false;
  state.interactionComposerVisible = false;
  state.reminderComposerVisible = false;
  setActivePage("customers");
}

function toggleProfileEdit() {
  state.activeCustomerTab = "profile";
  state.profileEditVisible = !state.profileEditVisible;
  setActiveCustomerTab("profile");
  elements.customerEditPanel.classList.toggle("hidden", !state.profileEditVisible);
}

function toggleInteractionComposer() {
  state.interactionComposerVisible = !state.interactionComposerVisible;
  elements.interactionForm.classList.toggle("hidden", !state.interactionComposerVisible);
}

function toggleReminderComposer() {
  state.reminderComposerVisible = !state.reminderComposerVisible;
  elements.taskForm.classList.toggle("hidden", !state.reminderComposerVisible);
}

window.crmActions = {
  openCreateCustomerFlow,
  openCustomerDetail,
  closeCustomerDetail,
  toggleProfileEdit,
  toggleInteractionComposer,
  toggleReminderComposer,
  deleteSelectedCustomer,
};

elements.newCustomerBtn.addEventListener("click", openCreateCustomerFlow);
elements.addCustomerPageBtn?.addEventListener("click", openCreateCustomerFlow);
elements.customerDetailBackBtn?.addEventListener("click", closeCustomerDetail);
elements.customerEditBtn?.addEventListener("click", toggleProfileEdit);
elements.logContactBtn?.addEventListener("click", toggleInteractionComposer);
elements.addReminderBtn?.addEventListener("click", toggleReminderComposer);

document.addEventListener("click", (event) => {
  const target = event.target.closest("#newCustomerBtn, #addCustomerPageBtn, #customerDetailBackBtn, #customerEditBtn, #logContactBtn, #addReminderBtn");
  if (!target) return;

  if (target.matches("#newCustomerBtn, #addCustomerPageBtn")) {
    event.preventDefault();
    openCreateCustomerFlow();
    return;
  }
  if (target.matches("#customerDetailBackBtn")) {
    event.preventDefault();
    closeCustomerDetail();
    return;
  }
  if (target.matches("#customerEditBtn")) {
    event.preventDefault();
    toggleProfileEdit();
    return;
  }
  if (target.matches("#logContactBtn")) {
    event.preventDefault();
    toggleInteractionComposer();
    return;
  }
  if (target.matches("#addReminderBtn")) {
    event.preventDefault();
    toggleReminderComposer();
  }
});

elements.detailTabs.forEach((item) => {
  item.addEventListener("click", () => {
    setActiveCustomerTab(item.dataset.customerTab);
  });
});

async function bootstrap() {
  const route = parseHashRoute();
  if (route.page === "customer-detail" && route.customerId) {
    state.selectedCustomerId = route.customerId;
    state.customerDetailVisible = true;
    setActivePage("customer-detail", { updateHash: false });
  } else if (route.page) {
    setActivePage(route.page, { updateHash: false });
  }
  if (elements.buildVersion) {
    elements.buildVersion.textContent = `Build ${BUILD_VERSION}`;
  }
  elements.interactionForm.querySelector("#interactionAt").value = new Date().toISOString().slice(0, 16);
  elements.taskForm.querySelector("#taskDueAt").value = new Date(Date.now() + 3 * 60 * 60 * 1000)
    .toISOString()
    .slice(0, 16);
  await refreshAll();
}

bootstrap().catch((error) => {
  console.error(error);
  alert(`ไม่สามารถโหลดระบบ CRM ได้: ${error.message}`);
});
