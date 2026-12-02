
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  getContentIdeas,
  createContentIdea,
  updateContentIdea,
  archiveContentIdea,
} from "../services/api";
import "./ContentIdeas.css";

const initialForm = {
  Topic: "",
  Niche: "",
  Target_Platform: "Instagram",
  Content_Type: "Educational",
  Target_Audience: "",
  Keywords: "",
  Priority: "Medium",
};

export default function ContentIdeas() {
  const [ideas, setIdeas] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");
  const [platformFilter, setPlatformFilter] = useState("All");
  const [modalOpen, setModalOpen] = useState(false);
  const [editingIdea, setEditingIdea] = useState(null);
  const [form, setForm] = useState(initialForm);
  const [saving, setSaving] = useState(false);

  const loadIdeas = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await getContentIdeas();
      setIdeas(result.data || []);
    } catch (err) {
      setError(err.message || "Unable to load content ideas.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadIdeas();
  }, [loadIdeas]);

  const filteredIdeas = useMemo(() => {
    return ideas.filter((idea) => {
      const searchText = search.toLowerCase();

      const matchesSearch = [
        idea.Topic,
        idea.Niche,
        idea.Keywords,
      ].some((value) =>
        String(value || "").toLowerCase().includes(searchText)
      );

      const matchesStatus =
        statusFilter === "All" || idea.Status === statusFilter;

      const matchesPlatform =
        platformFilter === "All" ||
        idea.Target_Platform === platformFilter;

      return matchesSearch && matchesStatus && matchesPlatform;
    });
  }, [ideas, search, statusFilter, platformFilter]);

  function openCreateModal() {
    setEditingIdea(null);
    setForm(initialForm);
    setModalOpen(true);
  }

  function openEditModal(idea) {
    setEditingIdea(idea);

    setForm({
      Topic: idea.Topic || "",
      Niche: idea.Niche || "",
      Target_Platform: idea.Target_Platform || "Instagram",
      Content_Type: idea.Content_Type || "Educational",
      Target_Audience: idea.Target_Audience || "",
      Keywords: idea.Keywords || "",
      Priority: idea.Priority || "Medium",
    });

    setModalOpen(true);
  }

  function handleFormChange(event) {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");

    try {
      if (editingIdea) {
        await updateContentIdea(editingIdea.Idea_ID, form);
      } else {
        await createContentIdea(form);
      }

      setModalOpen(false);
      setForm(initialForm);
      setEditingIdea(null);

      await loadIdeas();
    } catch (err) {
      setError(err.message || "Unable to save content idea.");
    } finally {
      setSaving(false);
    }
  }

  async function handleArchive(idea) {
    const confirmed = window.confirm(
      `Are you sure you want to archive "${idea.Topic}"?`
    );

    if (!confirmed) return;

    try {
      await archiveContentIdea(idea.Idea_ID);
      await loadIdeas();
    } catch (err) {
      setError(err.message || "Unable to archive content idea.");
    }
  }

  const activeCount = ideas.filter(
    (idea) => idea.Status !== "Archived"
  ).length;

  const archivedCount = ideas.filter(
    (idea) => idea.Status === "Archived"
  ).length;

  return (
    <div className="content-ideas-page">
      <div className="content-page-header">
        <div>
          <h1>Content Ideas</h1>
          <p>Manage and organize your content ideas.</p>
        </div>

        <button onClick={openCreateModal}>
          + Create Idea
        </button>
      </div>

      {error && (
        <div className="content-error" role="alert">
          {error}
        </div>
      )}

      <div className="content-stats">
        <div className="content-stat-card">
          <span>Total Ideas</span>
          <strong>{ideas.length}</strong>
        </div>

        <div className="content-stat-card">
          <span>Active Ideas</span>
          <strong>{activeCount}</strong>
        </div>

        <div className="content-stat-card">
          <span>Archived Ideas</span>
          <strong>{archivedCount}</strong>
        </div>
      </div>

      <div className="content-toolbar">
        <input
          type="search"
          placeholder="Search topics, niches or keywords..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />

        <select
          value={platformFilter}
          onChange={(event) => setPlatformFilter(event.target.value)}
        >
          <option value="All">All Platforms</option>
          <option value="Instagram">Instagram</option>
          <option value="Facebook">Facebook</option>
          <option value="LinkedIn">LinkedIn</option>
        </select>

        <select
          value={statusFilter}
          onChange={(event) => setStatusFilter(event.target.value)}
        >
          <option value="All">All Statuses</option>
          <option value="New">New</option>
          <option value="Archived">Archived</option>
        </select>
      </div>

      <div className="content-table-wrapper">
        {loading ? (
          <p className="content-loading">Loading content ideas...</p>
        ) : filteredIdeas.length === 0 ? (
          <div className="content-empty">
            <h3>No content ideas found</h3>
            <p>Create a new idea or change your search filters.</p>
          </div>
        ) : (
          <table className="content-table">
            <thead>
              <tr>
                <th>Topic</th>
                <th>Platform</th>
                <th>Content Type</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Created</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {filteredIdeas.map((idea) => (
                <tr key={idea.Idea_ID}>
                  <td>
                    <strong>{idea.Topic}</strong>
                    <small>{idea.Niche}</small>
                  </td>

                  <td>{idea.Target_Platform}</td>
                  <td>{idea.Content_Type}</td>
                  <td>{idea.Priority}</td>

                  <td>
                    <span
                      className={`idea-status ${String(
                        idea.Status || "New"
                      ).toLowerCase()}`}
                    >
                      {idea.Status || "New"}
                    </span>
                  </td>

                  <td>
                    {idea.Created_At
                      ? new Date(idea.Created_At).toLocaleDateString()
                      : "—"}
                  </td>

                  <td>
                    <div className="idea-actions">
                      <button
                        type="button"
                        onClick={() => openEditModal(idea)}
                      >
                        Edit
                      </button>

                      {idea.Status !== "Archived" && (
                        <button
                          type="button"
                          onClick={() => handleArchive(idea)}
                        >
                          Archive
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <div className="idea-modal-overlay">
          <div className="idea-modal">
            <div className="idea-modal-header">
              <div>
                <h2>
                  {editingIdea ? "Edit Content Idea" : "Create Content Idea"}
                </h2>
                <p>Enter the details for your content idea.</p>
              </div>

              <button
                type="button"
                onClick={() => setModalOpen(false)}
                disabled={saving}
              >
                ×
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <label>
                Topic
                <input
                  name="Topic"
                  value={form.Topic}
                  onChange={handleFormChange}
                  minLength={3}
                  maxLength={500}
                  required
                />
              </label>

              <label>
                Niche
                <input
                  name="Niche"
                  value={form.Niche}
                  onChange={handleFormChange}
                  minLength={2}
                  maxLength={150}
                  required
                />
              </label>

              <label>
                Target Platform
                <select
                  name="Target_Platform"
                  value={form.Target_Platform}
                  onChange={handleFormChange}
                >
                  <option>Instagram</option>
                  <option>Facebook</option>
                  <option>LinkedIn</option>
                </select>
              </label>

              <label>
                Content Type
                <select
                  name="Content_Type"
                  value={form.Content_Type}
                  onChange={handleFormChange}
                >
                  <option>Educational</option>
                  <option>Promotional</option>
                  <option>Informational</option>
                  <option>Entertainment</option>
                  <option>Engagement</option>
                  <option>Storytelling</option>
                </select>
              </label>

              <label>
                Target Audience
                <input
                  name="Target_Audience"
                  value={form.Target_Audience}
                  onChange={handleFormChange}
                  minLength={2}
                  maxLength={200}
                  required
                />
              </label>

              <label>
                Keywords
                <textarea
                  name="Keywords"
                  value={form.Keywords}
                  onChange={handleFormChange}
                  maxLength={1000}
                  rows={3}
                />
              </label>

              <label>
                Priority
                <select
                  name="Priority"
                  value={form.Priority}
                  onChange={handleFormChange}
                >
                  <option>Low</option>
                  <option>Medium</option>
                  <option>High</option>
                  <option>Urgent</option>
                </select>
              </label>

              <div className="idea-modal-actions">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  disabled={saving}
                >
                  Cancel
                </button>

                <button type="submit" disabled={saving}>
                  {saving
                    ? "Saving..."
                    : editingIdea
                      ? "Save Changes"
                      : "Create Idea"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
