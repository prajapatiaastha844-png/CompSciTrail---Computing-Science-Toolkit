import React, { useEffect, useState } from "react";
import { Button, Dialog, Input, Table } from "../../components/common";
import { apiRequest } from "../../helpers";

export default function WebAdminPanel({ user, onOpenLogin }) {
  const [accounts, setAccounts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [resources, setResources] = useState([]);
  const [summary, setSummary] = useState(null);
  const [statusText, setStatusText] = useState("Ready for Web Admin.");
  const [activeTab, setActiveTab] = useState("resources");
  const [filterText, setFilterText] = useState("");
  const [infoOpen, setInfoOpen] = useState(false);

  // Category form state
  const [catName, setCatName] = useState("");
  const [catDesc, setCatDesc] = useState("");

  // Resource form state (with AI-Based Resource Tagging)
  const [resTitle, setResTitle] = useState("");
  const [resCategory, setResCategory] = useState("");
  const [resDifficulty, setResDifficulty] = useState("Beginner");
  const [resSummary, setResSummary] = useState("");
  const [resContent, setResContent] = useState("");
  const [previewTags, setPreviewTags] = useState([]);

  async function loadAdminData() {
    if (!user) {
      setAccounts([]);
      setSummary(null);
      setStatusText("Sign in as a staff/admin user to manage users, categories, and resources.");
      return;
    }
    if (user.is_staff === false) {
      setAccounts([]);
      setSummary(null);
      setStatusText(
        `Signed in as "${user.username}" (${user.role || "learner"}). Admin Dashboard requires staff privileges.`
      );
      return;
    }
    try {
      const [usersRes, dashRes, catRes, resRes] = await Promise.all([
        apiRequest("/accounts/users/"),
        apiRequest("/web-admin/dashboard/"),
        apiRequest("/curriculum/categories/"),
        apiRequest("/curriculum/resources/"),
      ]);
      setAccounts(usersRes.data || []);
      setSummary(dashRes.data || null);
      const loadedCats = catRes.results || [];
      setCategories(loadedCats);
      if (loadedCats.length > 0 && !resCategory) {
        setResCategory(String(loadedCats[0].id));
      }
      setResources(resRes.results || []);
      setStatusText("Admin Dashboard connected.");
    } catch (err) {
      setStatusText(err.message || "Unable to load Web Admin data.");
    }
  }

  useEffect(() => {
    loadAdminData();
  }, [user]);

  async function handleCreateCategory(e) {
    e.preventDefault();
    if (!catName.trim()) return;
    try {
      await apiRequest("/curriculum/categories/", {
        method: "POST",
        body: JSON.stringify({ name: catName.trim(), description: catDesc.trim() }),
      });
      setCatName("");
      setCatDesc("");
      await loadAdminData();
    } catch (err) {
      setStatusText(err.message);
    }
  }

  async function handleDeleteCategory(id) {
    try {
      await apiRequest(`/curriculum/categories/${id}/`, { method: "DELETE" });
      await loadAdminData();
    } catch (err) {
      setStatusText(err.message);
    }
  }

  async function handleGenerateAiTags() {
    try {
      const selectedCatObj = categories.find((c) => String(c.id) === String(resCategory));
      const res = await apiRequest("/curriculum/resources/auto-tag/", {
        method: "POST",
        body: JSON.stringify({
          title: resTitle,
          summary: resSummary,
          content: resContent,
          category_name: selectedCatObj?.name || "",
        }),
      });
      setPreviewTags(res.data?.tags || []);
    } catch (err) {
      setStatusText(err.message);
    }
  }

  async function handleCreateResource(e) {
    e.preventDefault();
    if (!resTitle.trim() || !resCategory || !resContent.trim()) return;
    try {
      await apiRequest("/curriculum/resources/", {
        method: "POST",
        body: JSON.stringify({
          category: Number(resCategory),
          title: resTitle.trim(),
          difficulty: resDifficulty,
          summary: resSummary.trim(),
          content: resContent.trim(),
          tags: previewTags.length > 0 ? previewTags : undefined,
          auto_tag: true,
        }),
      });
      setResTitle("");
      setResSummary("");
      setResContent("");
      setPreviewTags([]);
      await loadAdminData();
    } catch (err) {
      setStatusText(err.message);
    }
  }

  async function handleDeleteResource(id) {
    try {
      await apiRequest(`/curriculum/resources/${id}/`, { method: "DELETE" });
      await loadAdminData();
    } catch (err) {
      setStatusText(err.message);
    }
  }

  async function handleToggleUserActive(row) {
    try {
      await apiRequest(`/accounts/users/${row.id}/`, {
        method: "PATCH",
        body: JSON.stringify({ is_active: !row.is_active }),
      });
      await loadAdminData();
    } catch (err) {
      setStatusText(err.message);
    }
  }

  const accountColumns = [
    { key: "id", label: "ID" },
    { key: "username", label: "Username" },
    { key: "email", label: "Email" },
    { key: "role", label: "Role" },
    {
      key: "is_active",
      label: "Active",
      render: (row) => (row.is_active ? "Active" : "Disabled"),
    },
    {
      key: "actions",
      label: "Action",
      render: (row) => (
        <Button variant="secondary" onClick={() => handleToggleUserActive(row)}>
          {row.is_active ? "Disable" : "Enable"}
        </Button>
      ),
    },
  ];

  const categoryColumns = [
    { key: "id", label: "ID" },
    { key: "name", label: "Name" },
    { key: "resource_count", label: "Resources" },
    {
      key: "actions",
      label: "Action",
      render: (row) => (
        <Button variant="secondary" onClick={() => handleDeleteCategory(row.id)}>
          Delete
        </Button>
      ),
    },
  ];

  const resourceColumns = [
    { key: "title", label: "Title" },
    { key: "category_name", label: "Category" },
    { key: "difficulty", label: "Level" },
    {
      key: "tags",
      label: "AI Tags",
      render: (row) => (row.tags || []).map((t) => `#${t}`).join(", "),
    },
    {
      key: "actions",
      label: "Action",
      render: (row) => (
        <Button variant="secondary" onClick={() => handleDeleteResource(row.id)}>
          Delete
        </Button>
      ),
    },
  ];

  const filteredAccounts = accounts.filter((acc) =>
    acc.username.toLowerCase().includes(filterText.trim().toLowerCase())
  );

  return (
    <>
      <section className="cst-card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
          <div>
            <h1>Admin Dashboard</h1>
            <p>{statusText}</p>
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            {!user && (
              <Button variant="primary" onClick={onOpenLogin}>
                Admin Sign In
              </Button>
            )}
            <Button variant="secondary" onClick={() => setInfoOpen(true)}>
              Platform Info
            </Button>
          </div>
        </div>
        {summary && (
          <div className="cst-stats-grid">
            <div className="cst-stat-box">
              <div className="cst-stat-box__value">{summary.users_count}</div>
              <div className="cst-stat-box__label">Registered Users</div>
            </div>
            <div className="cst-stat-box">
              <div className="cst-stat-box__value">{summary.categories_count}</div>
              <div className="cst-stat-box__label">Categories</div>
            </div>
            <div className="cst-stat-box">
              <div className="cst-stat-box__value">{summary.resources_count}</div>
              <div className="cst-stat-box__label">Learning Resources</div>
            </div>
            <div className="cst-stat-box">
              <div className="cst-stat-box__value">{summary.tracks_count}</div>
              <div className="cst-stat-box__label">Tracks</div>
            </div>
          </div>
        )}
      </section>

      {user?.is_staff && (
        <>
          <div className="cst-pill-row">
            <Button
              variant={activeTab === "resources" ? "primary" : "secondary"}
              onClick={() => setActiveTab("resources")}
            >
              Manage Resources & AI Tags
            </Button>
            <Button
              variant={activeTab === "categories" ? "primary" : "secondary"}
              onClick={() => setActiveTab("categories")}
            >
              Manage Categories
            </Button>
            <Button
              variant={activeTab === "users" ? "primary" : "secondary"}
              onClick={() => setActiveTab("users")}
            >
              Manage Users
            </Button>
          </div>

          {activeTab === "resources" && (
            <section className="cst-card">
              <h2>Add Learning Resource (with AI-Based Tagging)</h2>
              <form onSubmit={handleCreateResource}>
                <Input
                  id="res-title"
                  label="Title"
                  value={resTitle}
                  onChange={(e) => setResTitle(e.target.value)}
                  placeholder="e.g. Introduction to Graph Algorithms"
                  required
                />
                <div className="cst-field">
                  <label className="cst-field__label" htmlFor="res-category">Category</label>
                  <select
                    id="res-category"
                    className="cst-field__input"
                    value={resCategory}
                    onChange={(e) => setResCategory(e.target.value)}
                    required
                  >
                    {categories.map((cat) => (
                      <option key={cat.id} value={cat.id}>{cat.name}</option>
                    ))}
                  </select>
                </div>
                <div className="cst-field">
                  <label className="cst-field__label" htmlFor="res-difficulty">Difficulty</label>
                  <select
                    id="res-difficulty"
                    className="cst-field__input"
                    value={resDifficulty}
                    onChange={(e) => setResDifficulty(e.target.value)}
                  >
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                </div>
                <Input
                  id="res-summary"
                  label="Summary"
                  value={resSummary}
                  onChange={(e) => setResSummary(e.target.value)}
                  placeholder="Brief overview of the tutorial"
                />
                <div className="cst-field">
                  <label className="cst-field__label" htmlFor="res-content">Content</label>
                  <textarea
                    id="res-content"
                    className="cst-textarea"
                    value={resContent}
                    onChange={(e) => setResContent(e.target.value)}
                    placeholder="Write educational material or tutorial content..."
                    required
                  />
                </div>
                {previewTags.length > 0 && (
                  <div className="cst-pill-row">
                    {previewTags.map((tag) => (
                      <span key={tag} className="cst-tag">#{tag}</span>
                    ))}
                  </div>
                )}
                <div style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap" }}>
                  <Button variant="secondary" onClick={handleGenerateAiTags}>
                    Preview AI Tags
                  </Button>
                  <Button type="submit">Save Resource</Button>
                </div>
              </form>

              <Table
                columns={resourceColumns}
                data={resources}
                emptyMessage="No learning resources yet."
              />
            </section>
          )}

          {activeTab === "categories" && (
            <section className="cst-card">
              <h2>Manage Learning Categories</h2>
              <form onSubmit={handleCreateCategory} style={{ marginBottom: 16 }}>
                <Input
                  id="cat-name"
                  label="Category Name"
                  value={catName}
                  onChange={(e) => setCatName(e.target.value)}
                  placeholder="e.g. Operating Systems"
                  required
                />
                <Input
                  id="cat-desc"
                  label="Description"
                  value={catDesc}
                  onChange={(e) => setCatDesc(e.target.value)}
                  placeholder="Category summary"
                />
                <Button type="submit">Add Category</Button>
              </form>
              <Table
                columns={categoryColumns}
                data={categories}
                emptyMessage="No categories found."
              />
            </section>
          )}

          {activeTab === "users" && (
            <section className="cst-card">
              <Input
                id="admin-user-filter"
                label="Filter Registered Users"
                value={filterText}
                onChange={(e) => setFilterText(e.target.value)}
                placeholder="Search by username..."
              />
              <Table
                columns={accountColumns}
                data={filteredAccounts}
                emptyMessage="No accounts found."
              />
            </section>
          )}
        </>
      )}

      <Dialog
        open={infoOpen}
        title="CompSciTrail — Admin Dashboard"
        onClose={() => setInfoOpen(false)}
      >
        <p>
          Manage registered users, organize learning categories, publish tutorials,
          and automatically tag educational resources using AI-Based Resource Tagging.
        </p>
      </Dialog>
    </>
  );
}
