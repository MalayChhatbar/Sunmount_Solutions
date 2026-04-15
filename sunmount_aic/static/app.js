function optionListHtml() {
  const codes = window.PRODUCT_CODES || [];
  return codes.map((code) => `<option value="${code}">${code}</option>`).join("");
}

function addOrderLine() {
  const target = document.getElementById("order-lines");
  if (!target) return;
  const row = document.createElement("div");
  row.className = "grid line-row";
  row.innerHTML = `
    <select class="line-product">${optionListHtml()}</select>
    <input class="line-qty" type="number" min="1" value="1" />
    <input class="line-price" type="number" step="0.01" placeholder="Unit price (optional)" />
    <button type="button" onclick="this.parentElement.remove()">Remove</button>
  `;
  target.appendChild(row);
}

function addRawLine() {
  const target = document.getElementById("raw-lines");
  if (!target) return;
  const row = document.createElement("div");
  row.className = "grid line-row";
  row.innerHTML = `
    <select class="raw-product">${optionListHtml()}</select>
    <input class="raw-qty" type="number" min="1" value="1" />
    <button type="button" onclick="this.parentElement.remove()">Remove</button>
  `;
  target.appendChild(row);
}

function addOutputLine(containerId) {
  const target = document.getElementById(containerId);
  if (!target) return;
  const row = document.createElement("div");
  row.className = "grid line-row";
  row.innerHTML = `
    <select class="output-product">${optionListHtml()}</select>
    <input class="output-qty" type="number" min="1" value="1" />
    <button type="button" onclick="this.parentElement.remove()">Remove</button>
  `;
  target.appendChild(row);
}

document.addEventListener("DOMContentLoaded", () => {
  addOrderLine();
  addRawLine();

  const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const ws = new WebSocket(`${protocol}//${window.location.host}/ws/events`);

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log("Real-time event:", data);
    // Simple logic: if on certain pages, reload to show new data.
    // In a more complex app, we'd update specific DOM elements.
    const path = window.location.pathname;
    if (
      (data.event === "stock_changed" && path === "/products") ||
      (data.event === "order_created" && path === "/orders") ||
      (data.event === "order_updated" && path === "/orders") ||
      (data.event === "wip_started" && path === "/manufacturing") ||
      (data.event === "wip_completed" && path === "/manufacturing")
    ) {
      window.location.reload();
    }
  };

  const orderForm = document.getElementById("order-form");
  if (orderForm) {
    orderForm.addEventListener("submit", (event) => {
      const rows = [...document.querySelectorAll("#order-lines .line-row")];
      const items = rows
        .map((row) => {
          const product_code = row.querySelector(".line-product")?.value;
          const quantity = parseInt(row.querySelector(".line-qty")?.value || "0", 10);
          const unitPriceRaw = row.querySelector(".line-price")?.value || "";
          const parsed = { product_code, quantity };
          if (unitPriceRaw !== "") parsed.unit_price = Number(unitPriceRaw);
          return parsed;
        })
        .filter((item) => item.product_code && item.quantity > 0);
      if (!items.length) {
        event.preventDefault();
        alert("Add at least one product.");
        return;
      }
      document.getElementById("items_json").value = JSON.stringify(items);
    });
  }

  const wipStartForm = document.getElementById("wip-start-form");
  if (wipStartForm) {
    wipStartForm.addEventListener("submit", (event) => {
      const rows = [...document.querySelectorAll("#raw-lines .line-row")];
      const raw = rows
        .map((row) => ({
          product_code: row.querySelector(".raw-product")?.value,
          quantity: parseInt(row.querySelector(".raw-qty")?.value || "0", 10),
        }))
        .filter((item) => item.product_code && item.quantity > 0);
      if (!raw.length) {
        event.preventDefault();
        alert("Add at least one raw material.");
        return;
      }
      document.getElementById("raw_materials_json").value = JSON.stringify(raw);
    });
  }

  // Handle dynamic output rows for manufacturing complete forms
  document.querySelectorAll(".complete-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const batchId = form.dataset.batch;
      const rows = [...form.querySelectorAll(".output-lines .line-row")];
      const outputs = rows
        .map((row) => ({
          product_code: row.querySelector(".output-product")?.value,
          quantity: parseInt(row.querySelector(".output-qty")?.value || "0", 10),
        }))
        .filter((item) => item.product_code && item.quantity > 0);
      if (!outputs.length) {
        event.preventDefault();
        alert("Add at least one output product.");
        return;
      }
      form.querySelector(".outputs-json-field").value = JSON.stringify(outputs);
    });
  });

  const partnerSearch = document.getElementById("partner-search");
  const partnerSelect = document.querySelector('select[name="partner_id"]');
  if (partnerSearch && partnerSelect) {
    partnerSearch.addEventListener("input", () => {
      const q = partnerSearch.value.toLowerCase().trim();
      [...partnerSelect.options].forEach((opt) => {
        const text = opt.textContent.toLowerCase();
        opt.style.display = text.includes(q) ? "" : "none";
        if (text.includes(q) && !opt.disabled) {
           // auto-select first match for speed
           // partnerSelect.value = opt.value; 
        }
      });
    });
  }

  const orderSearch = document.getElementById("order-search");
  if (orderSearch) {
    orderSearch.addEventListener("input", () => {
      const q = orderSearch.value.toLowerCase().trim();
      document.querySelectorAll("#order-list .list-item").forEach((el) => {
        const text = (el.textContent || "").toLowerCase();
        el.style.display = text.includes(q) ? "" : "none";
      });
    });
  }
});

