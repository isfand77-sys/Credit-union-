# Credit Union Management System - Frontend

A modern React + TypeScript frontend for the Credit Union Management System. This application provides both admin and member interfaces for managing credit union operations.

## 🚀 Features

### Admin Dashboard
- **Member Management**: CRUD operations for credit union members
- **Loan Management**: Create and manage loans for members and external clients
- **Payment Processing**: Record loan payments and track balances
- **Interest Distribution**: View and manage profit sharing
- **Financial Reports**: Comprehensive analytics and reporting
- **Real-time Dashboard**: Overview of key metrics and KPIs

### Member Portal
- **Personal Dashboard**: View balance, deposits, and interest earned
- **Transaction History**: Complete record of all financial activities
- **Loan Information**: View loans as borrower or guarantor
- **Interest Distributions**: Track profit sharing from credit union

### Technical Features
- **JWT Authentication**: Secure login and session management
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Real-time Updates**: Live data synchronization
- **Modern UI**: Built with TailwindCSS and ShadCN/UI components
- **Type Safety**: Full TypeScript implementation

## 🛠️ Technology Stack

- **React 18** with TypeScript
- **Vite** for fast development and building
- **TailwindCSS** for styling
- **ShadCN/UI** for component library
- **React Query** for state management and caching
- **Axios** for API communication
- **React Router v6** for navigation
- **Recharts** for data visualization
- **React Hot Toast** for notifications

## 📋 Prerequisites

- Node.js 18+ 
- npm or yarn
- Backend API running on http://localhost:8000

## 🚀 Quick Start

### Option 1: Local Development

1. **Clone and navigate to the project**
   ```bash
   cd credit_union_frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API URL
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

5. **Open your browser**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

### Option 2: Docker

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Database: localhost:5432

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# API Configuration
VITE_API_URL=http://localhost:8000

# For production
VITE_API_URL=https://your-api-domain.com
```

### API Integration

The frontend connects to the backend API through the following endpoints:

- **Authentication**: `/auth/login`, `/auth/register`
- **Members**: `/api/v1/members/*`
- **Loans**: `/api/v1/loans/*`
- **Payments**: `/api/v1/payments/*`
- **Distributions**: `/api/v1/distributions/*`
- **Reports**: `/api/v1/reports/*`

## 📱 User Interface

### Admin Dashboard
- **Sidebar Navigation**: Easy access to all features
- **Responsive Tables**: Sortable and filterable data tables
- **Modal Forms**: Clean forms for creating/editing records
- **Real-time Charts**: Visual representation of financial data
- **Quick Actions**: Common tasks easily accessible

### Member Portal
- **Personal Overview**: Key metrics and recent activity
- **Transaction History**: Detailed financial records
- **Loan Dashboard**: Current loans and payment status
- **Interest Tracking**: Profit sharing history

## 🔐 Authentication

The application uses JWT-based authentication:

1. **Login**: Users authenticate with email/password
2. **Token Storage**: JWT stored in localStorage
3. **Auto-refresh**: Automatic token renewal
4. **Route Protection**: Secure access to admin/member areas
5. **Logout**: Secure session termination

### User Roles
- **Admin**: Full access to all features
- **Member**: Access to personal portal only

## 📊 Data Management

### State Management
- **React Query**: Server state management and caching
- **Context API**: Authentication and user state
- **Local State**: Component-level state with hooks

### API Integration
- **Axios**: HTTP client with interceptors
- **Error Handling**: Comprehensive error management
- **Loading States**: User-friendly loading indicators
- **Optimistic Updates**: Immediate UI feedback

## 🎨 UI Components

### Design System
- **TailwindCSS**: Utility-first CSS framework
- **ShadCN/UI**: Pre-built component library
- **Responsive**: Mobile-first design approach
- **Accessibility**: WCAG compliant components

### Key Components
- **Layout**: Header, Sidebar, Navigation
- **Forms**: Input, Button, Modal, Select
- **Data Display**: Tables, Cards, Charts
- **Feedback**: Toast notifications, Loading states

## 📈 Charts and Analytics

### Dashboard Metrics
- **Total Members**: Active and inactive counts
- **Financial Overview**: Balances, loans, distributions
- **Performance Indicators**: Key business metrics
- **Trend Analysis**: Historical data visualization

### Member Analytics
- **Personal Balance**: Current account status
- **Transaction History**: Complete financial record
- **Interest Tracking**: Profit sharing over time
- **Loan Performance**: Payment history and status

## 🚀 Deployment

### Production Build
```bash
npm run build
```

### Docker Deployment
```bash
# Build the image
docker build -t credit-union-frontend .

# Run the container
docker run -p 3000:3000 credit-union-frontend
```

### Environment Configuration
- **Development**: `npm run dev`
- **Production**: `npm run build && npm run preview`
- **Docker**: `docker-compose up`

## 🔧 Development

### Available Scripts
- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

### Code Structure
```
src/
├── api/           # API layer and HTTP client
├── components/    # Reusable UI components
├── contexts/      # React contexts (Auth, etc.)
├── hooks/         # Custom React hooks
├── pages/         # Page components
├── routes/        # Routing configuration
├── types/         # TypeScript type definitions
├── utils/         # Utility functions
└── main.tsx       # Application entry point
```

### Key Features Implementation
- **Authentication Flow**: Login/Register with JWT
- **Protected Routes**: Role-based access control
- **Data Fetching**: React Query for server state
- **Form Handling**: Controlled components with validation
- **Error Boundaries**: Graceful error handling
- **Loading States**: User experience optimization

## 🧪 Testing

### Manual Testing
1. **Authentication**: Login/Register flows
2. **Navigation**: Route protection and redirects
3. **Data Operations**: CRUD operations
4. **Responsive Design**: Mobile/tablet/desktop
5. **Error Handling**: Network failures and validation

### Browser Support
- **Chrome**: Latest 2 versions
- **Firefox**: Latest 2 versions
- **Safari**: Latest 2 versions
- **Edge**: Latest 2 versions

## 🐛 Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Check VITE_API_URL in .env
   - Verify backend is running on correct port
   - Check CORS configuration

2. **Authentication Issues**
   - Clear localStorage and try again
   - Check JWT token expiration
   - Verify backend auth endpoints

3. **Build Errors**
   - Clear node_modules and reinstall
   - Check TypeScript errors
   - Verify all dependencies are installed

4. **Docker Issues**
   - Check container logs: `docker-compose logs`
   - Verify port availability
   - Check network connectivity

### Debug Mode
```bash
# Enable debug logging
VITE_DEBUG=true npm run dev

# Check API connectivity
curl http://localhost:8000/health
```

## 📚 API Documentation

The frontend integrates with the following backend endpoints:

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration

### Members
- `GET /api/v1/members` - List members
- `POST /api/v1/members` - Create member
- `GET /api/v1/members/{id}` - Get member details
- `PUT /api/v1/members/{id}` - Update member
- `DELETE /api/v1/members/{id}` - Deactivate member

### Loans
- `GET /api/v1/loans` - List loans
- `POST /api/v1/loans` - Create loan
- `GET /api/v1/loans/{id}` - Get loan details
- `PUT /api/v1/loans/{id}` - Update loan
- `DELETE /api/v1/loans/{id}` - Delete loan

### Payments
- `GET /api/v1/payments` - List payments
- `POST /api/v1/payments` - Create payment
- `PUT /api/v1/payments/{id}` - Update payment
- `DELETE /api/v1/payments/{id}` - Delete payment

### Reports
- `GET /api/v1/reports/credit-union/summary` - Credit union overview
- `GET /api/v1/reports/members/balances` - Member balances
- `GET /api/v1/reports/loans/performance` - Loan performance
- `GET /api/v1/reports/cash-flow` - Cash flow report

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Check browser console for errors
4. Verify backend API is running
5. Create an issue in the repository

---

**Built with ❤️ for Credit Union Management**
