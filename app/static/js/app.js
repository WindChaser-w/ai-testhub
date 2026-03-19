document.addEventListener('DOMContentLoaded', () => {
    // State management
    let projects = [];
    let currentProject = null;
    let currentDocument = null;
    let currentTask = null;
    let pollInterval = null;

    // DOM Elements
    const projectList = document.getElementById('project-list');
    const currentProjectName = document.getElementById('current-project-name');
    const projectDashboard = document.getElementById('project-dashboard');
    const welcomeScreen = document.getElementById('welcome-screen');
    const btnNewProject = document.getElementById('btn-new-project');
    const modalProject = document.getElementById('modal-project');
    const btnSaveProject = document.getElementById('btn-save-project');
    const btnCancelProject = document.getElementById('btn-cancel-project');
    const inputProjectName = document.getElementById('input-project-name');
    const inputProjectDesc = document.getElementById('input-project-desc');
    
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const uploadStatus = document.getElementById('upload-status');
    const uploadProgress = document.getElementById('upload-progress');
    const filenameDisplay = document.getElementById('filename-display');
    
    const btnGenerate = document.getElementById('btn-generate');
    const syncAutomation = document.getElementById('sync-automation');
    const caseCountSelect = document.getElementById('case-count');
    const taskProgressSection = document.getElementById('task-progress-section');
    const taskStatusText = document.getElementById('task-status-text');
    const taskPercentage = document.getElementById('task-percentage');
    const taskProgressBar = document.getElementById('task-progress-bar');
    
    const caseListBody = document.getElementById('case-list-body');
    const btnExport = document.getElementById('btn-export');
    const modalEditCase = document.getElementById('modal-edit-case');
    const btnSaveEdit = document.getElementById('btn-save-edit');
    const btnCancelEdit = document.getElementById('btn-cancel-edit');
    const editCaseTitle = document.getElementById('edit-case-title');
    const editCasePrecondition = document.getElementById('edit-case-precondition');
    const editCaseSteps = document.getElementById('edit-case-steps');
    const editCaseExpected = document.getElementById('edit-case-expected');

    const modalViewCode = document.getElementById('modal-view-code');
    const codePreview = document.getElementById('code-preview');
    const btnCopyCode = document.getElementById('btn-copy-code');
    const btnCloseCode = document.getElementById('btn-close-code');

    let currentEditingCase = null;

    // --- Projects ---
    async function loadProjects() {
        try {
            const response = await fetch('/api/projects/');
            projects = await response.json();
            renderProjectList();
        } catch (error) {
            console.error('Failed to load projects:', error);
        }
    }

    function renderProjectList() {
        projectList.innerHTML = '';
        projects.forEach(project => {
            const div = document.createElement('div');
            div.className = `project-item ${currentProject?.id === project.id ? 'active' : ''}`;
            div.innerHTML = `
                <div class="project-info">
                    <h4>${project.name}</h4>
                    <span>${project.case_count} 个用例</span>
                </div>
                <button class="btn-delete-project btn-icon" data-id="${project.id}">
                    <i class="ri-delete-bin-line"></i>
                </button>
            `;
            div.onclick = (e) => {
                if (e.target.closest('.btn-delete-project')) return;
                selectProject(project);
            };
            
            const btnDelete = div.querySelector('.btn-delete-project');
            btnDelete.onclick = async (e) => {
                e.stopPropagation();
                if (confirm('确定删除该项目及其所有数据吗？')) {
                    await deleteProject(project.id);
                }
            };
            
            projectList.appendChild(div);
        });
    }

    async function deleteProject(id) {
        try {
            await fetch(`/api/projects/${id}`, { method: 'DELETE' });
            if (currentProject?.id === id) {
                currentProject = null;
                showWelcome();
            }
            loadProjects();
        } catch (error) {
            alert('删除项目失败');
        }
    }

    function selectProject(project) {
        currentProject = project;
        currentProjectName.textContent = project.name;
        projectDashboard.classList.remove('hidden');
        welcomeScreen.classList.add('hidden');
        btnExport.disabled = project.case_count === 0;
        renderProjectList();
        loadCases();
    }

    function showWelcome() {
        projectDashboard.classList.add('hidden');
        welcomeScreen.classList.remove('hidden');
        currentProjectName.textContent = '选择或创建一个项目';
    }

    btnNewProject.onclick = () => {
        modalProject.classList.remove('hidden');
    };

    btnCancelProject.onclick = () => {
        modalProject.classList.add('hidden');
        inputProjectName.value = '';
        inputProjectDesc.value = '';
    };

    btnSaveProject.onclick = async () => {
        const name = inputProjectName.value.trim();
        if (!name) return alert('请输入项目名称');
        
        try {
            const response = await fetch('/api/projects/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, description: inputProjectDesc.value })
            });
            const project = await response.json();
            modalProject.classList.add('hidden');
            inputProjectName.value = '';
            inputProjectDesc.value = '';
            await loadProjects();
            selectProject(project);
        } catch (error) {
            alert('创建项目失败');
        }
    };

    // --- Upload ---
    dropZone.onclick = () => fileInput.click();
    
    fileInput.onchange = (e) => {
        const file = e.target.files[0];
        if (file) handleFileUpload(file);
    };

    dropZone.ondragover = (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    };

    dropZone.ondragleave = () => dropZone.classList.remove('drag-over');

    dropZone.ondrop = (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file) handleFileUpload(file);
    };

    async function handleFileUpload(file) {
        if (!currentProject) return alert('请先选择一个项目');
        
        const formData = new FormData();
        formData.append('project_id', currentProject.id);
        formData.append('file', file);

        uploadStatus.classList.remove('hidden');
        filenameDisplay.textContent = file.name;
        uploadProgress.style.width = '0%';

        try {
            const response = await fetch('/api/upload/', {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || '上传失败');
            }
            
            currentDocument = await response.json();
            uploadProgress.style.width = '100%';
            setTimeout(() => {
                uploadStatus.classList.add('hidden');
                alert(`文件上传成功！识别到约 ${currentDocument.word_count} 个词。`);
            }, 500);
            
        } catch (error) {
            alert(error.message);
            uploadStatus.classList.add('hidden');
        }
    }

    // --- Generation ---
    btnGenerate.onclick = async () => {
        if (!currentProject || !currentDocument) {
            return alert('请先选择项目并上传文档');
        }

        const count = parseInt(caseCountSelect.value);
        const testType = document.querySelector('input[name="test-type"]:checked').value;
        const generateAutomation = syncAutomation.checked;

        try {
            const response = await fetch('/api/generate/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    project_id: currentProject.id,
                    document_id: currentDocument.id,
                    count: count,
                    test_type: testType,
                    generate_automation: generateAutomation
                })
            });
            
            const data = await response.json();
            currentTask = data.task_id;
            startPolling();
        } catch (error) {
            alert('启动生成任务失败');
        }
    };

    function startPolling() {
        taskProgressSection.classList.remove('hidden');
        btnGenerate.disabled = true;
        
        pollInterval = setInterval(async () => {
            try {
                const response = await fetch(`/api/generate/tasks/${currentTask}`);
                const task = await response.json();
                
                taskStatusText.textContent = task.status === 'processing' ? '正在生成测试用例...' : 
                                          task.status === 'completed' ? '生成完成！' :
                                          task.status === 'failed' ? '生成失败' : '任务排队中...';
                
                taskPercentage.textContent = `${task.progress}%`;
                taskProgressBar.style.width = `${task.progress}%`;
                
                if (task.status === 'completed') {
                    clearInterval(pollInterval);
                    btnGenerate.disabled = false;
                    setTimeout(() => {
                        taskProgressSection.classList.add('hidden');
                        loadCases();
                        loadProjects(); // Refresh case count in sidebar
                    }, 2000);
                } else if (task.status === 'failed') {
                    clearInterval(pollInterval);
                    btnGenerate.disabled = false;
                    alert(`生成失败: ${task.error_message}`);
                }
            } catch (error) {
                console.error('Polling failed:', error);
                // 如果连续多次轮询失败，可能服务器挂了，建议重置按钮状态
                clearInterval(pollInterval);
                btnGenerate.disabled = false;
                taskStatusText.textContent = "连接服务器失败，请检查后端运行状态";
            }
        }, 2000);
    }

    // --- Case Management ---
    async function loadCases() {
        if (!currentProject) return;
        
        try {
            const response = await fetch(`/api/projects/${currentProject.id}/cases`);
            const data = await response.json();
            renderCaseList(data.items);
            btnExport.disabled = data.total === 0;
        } catch (error) {
            console.error('Failed to load cases:', error);
        }
    }

    function renderCaseList(cases) {
        caseListBody.innerHTML = '';
        cases.forEach(c => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${c.case_id}</td>
                <td>
                    ${c.title}
                    ${c.automation_code ? '<span class="badge-auto">UI脚本已生成</span>' : ''}
                </td>
                <td><span class="badge">${c.test_type}</span></td>
                <td>
                    ${c.automation_code ? 
                        `<button class="btn-view-code btn-icon" title="查看代码"><i class="ri-code-box-line"></i></button>` : 
                        `<button class="btn-gen-code btn-icon" title="生成UI脚本"><i class="ri-play-circle-line"></i></button>`
                    }
                    <button class="btn-edit btn-icon"><i class="ri-edit-line"></i></button>
                    <button class="btn-delete btn-icon"><i class="ri-delete-bin-line"></i></button>
                </td>
            `;
            
            const btnView = tr.querySelector('.btn-view-code');
            if (btnView) btnView.onclick = () => showCodeModal(c.automation_code);
            
            const btnGen = tr.querySelector('.btn-gen-code');
            if (btnGen) btnGen.onclick = () => generateSingleScript(c.id);

            tr.querySelector('.btn-edit').onclick = () => showEditModal(c);
            tr.querySelector('.btn-delete').onclick = () => deleteCase(c.id);
            
            caseListBody.appendChild(tr);
        });
    }

    function showCodeModal(code) {
        codePreview.textContent = code;
        modalViewCode.classList.remove('hidden');
        // 触发 Prism 高亮
        if (window.Prism) {
            Prism.highlightElement(codePreview);
        }
    }

    btnCloseCode.onclick = () => modalViewCode.classList.add('hidden');
    btnCopyCode.onclick = () => {
        navigator.clipboard.writeText(codePreview.textContent);
        alert('代码已复制到剪贴板');
    };

    async function generateSingleScript(caseId) {
        try {
            const response = await fetch(`/api/generate/automation/${caseId}`, { method: 'POST' });
            const data = await response.json();
            currentTask = data.task_id;
            startPolling();
        } catch (error) {
            alert('启动脚本生成任务失败');
        }
    }

    function showEditModal(c) {
        currentEditingCase = c;
        editCaseTitle.value = c.title;
        editCasePrecondition.value = c.precondition;
        editCaseSteps.value = c.steps.join('\n');
        editCaseExpected.value = c.expected;
        modalEditCase.classList.remove('hidden');
    }

    btnCancelEdit.onclick = () => {
        modalEditCase.classList.add('hidden');
        currentEditingCase = null;
    };

    btnSaveEdit.onclick = async () => {
        if (!currentEditingCase) return;
        
        const updatedCase = {
            title: editCaseTitle.value,
            precondition: editCasePrecondition.value,
            steps: editCaseSteps.value.split('\n').filter(s => s.trim() !== ''),
            expected: editCaseExpected.value,
            test_type: currentEditingCase.test_type
        };

        try {
            await fetch(`/api/cases/${currentEditingCase.id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(updatedCase)
            });
            modalEditCase.classList.add('hidden');
            loadCases();
        } catch (error) {
            alert('更新失败');
        }
    };

    async function deleteCase(id) {
        if (!confirm('确定删除该用例吗？')) return;
        try {
            await fetch(`/api/cases/${id}`, { method: 'DELETE' });
            loadCases();
            loadProjects();
        } catch (error) {
            alert('删除失败');
        }
    }

    btnExport.onclick = () => {
        if (!currentProject) return;
        window.location.href = `/api/projects/${currentProject.id}/export`;
    };

    // Initial Load
    loadProjects();
});
