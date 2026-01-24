// CRM Service for Frontend
import { db } from './firebase.js';
import { collection, addDoc, getDoc, doc, updateDoc, query, where, getDocs } from 'firebase/firestore';

class CRMService {
    constructor() {
        this.collections = {
            customers: 'customers',
            applications: 'loan_applications',
            interactions: 'interactions',
            documents: 'documents',
            payments: 'payments'
        };
    }

    // Customer Management
    async createCustomer(customerData) {
        try {
            const docRef = await addDoc(collection(db, this.collections.customers), {
                ...customerData,
                created_at: new Date(),
                updated_at: new Date()
            });
            return docRef.id;
        } catch (error) {
            console.error('Error creating customer:', error);
            throw error;
        }
    }

    async getCustomer(customerId) {
        try {
            const docRef = doc(db, this.collections.customers, customerId);
            const docSnap = await getDoc(docRef);
            
            if (docSnap.exists()) {
                return { id: docSnap.id, ...docSnap.data() };
            } else {
                return null;
            }
        } catch (error) {
            console.error('Error getting customer:', error);
            throw error;
        }
    }

    // Loan Applications
    async createLoanApplication(applicationData) {
        try {
            const docRef = await addDoc(collection(db, this.collections.applications), {
                ...applicationData,
                status: 'APPLICATION',
                created_at: new Date(),
                updated_at: new Date()
            });
            return docRef.id;
        } catch (error) {
            console.error('Error creating loan application:', error);
            throw error;
        }
    }

    async getLoanApplications(customerId) {
        try {
            const q = query(
                collection(db, this.collections.applications),
                where('customer_id', '==', customerId)
            );
            const querySnapshot = await getDocs(q);
            
            const applications = [];
            querySnapshot.forEach((doc) => {
                applications.push({ id: doc.id, ...doc.data() });
            });
            
            return applications;
        } catch (error) {
            console.error('Error getting loan applications:', error);
            throw error;
        }
    }

    // Customer Interactions
    async logInteraction(interactionData) {
        try {
            const docRef = await addDoc(collection(db, this.collections.interactions), {
                ...interactionData,
                created_at: new Date()
            });
            return docRef.id;
        } catch (error) {
            console.error('Error logging interaction:', error);
            throw error;
        }
    }

    // Real-time updates
    async updateLoanStatus(applicationId, status) {
        try {
            const docRef = doc(db, this.collections.applications, applicationId);
            await updateDoc(docRef, {
                status: status,
                updated_at: new Date()
            });
            return true;
        } catch (error) {
            console.error('Error updating loan status:', error);
            throw error;
        }
    }

    // Analytics
    async getDashboardMetrics() {
        try {
            // Get total applications
            const applicationsSnapshot = await getDocs(collection(db, this.collections.applications));
            const totalApplications = applicationsSnapshot.size;

            // Get approved applications
            const approvedQuery = query(
                collection(db, this.collections.applications),
                where('status', '==', 'APPROVED')
            );
            const approvedSnapshot = await getDocs(approvedQuery);
            const approvedApplications = approvedSnapshot.size;

            return {
                totalApplications,
                approvedApplications,
                conversionRate: totalApplications > 0 ? (approvedApplications / totalApplications * 100).toFixed(1) : 0
            };
        } catch (error) {
            console.error('Error getting dashboard metrics:', error);
            throw error;
        }
    }
}

export default new CRMService();