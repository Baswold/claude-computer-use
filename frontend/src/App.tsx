import { createBrowserRouter, RouterProvider } from 'react-router-dom';
import { Layout } from './components/Layout';
import { Dashboard } from './pages/Dashboard';
import { ProjectDetail } from './pages/ProjectDetail';
import { WorkflowDetail } from './pages/WorkflowDetail';

const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />, 
    children: [
      { index: true, element: <Dashboard /> },
      { path: 'projects/:projectId', element: <ProjectDetail /> },
      { path: 'workflows/:workflowId', element: <WorkflowDetail /> },
    ],
  },
]);

export const App = () => <RouterProvider router={router} />;
