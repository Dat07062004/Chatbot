"""
AI Management Chatbot - Final Version
Complete solution for MVP AI Management Chatbot
"""

#==========================[YÊU CẦU A - CHATBOT AI TRÒ CHUYỆN NHƯ CON NGƯỜI BẰNG TIẾNG ANH]=================================

#++++++++++++++++[IMPORT CÁC THƯ VIỆN CẦN THIẾT]++++++++++++++++++++++++++++++++++++
import os
import json
import csv
from typing import Dict, List, Any, Optional
from datetime import datetime

# Google Gemini API - Để tích hợp AI chatbot
import google.generativeai as genai

# Google Search cho general knowledge questions
try:
    from googlesearch import search
except ImportError:
    search = None
    
import requests

#==========================[TIME ASSISTANT FUNCTIONS FROM TimeAssistant_chatbot.py]=================================

#++++++++++++++++[TIME ASSISTANT FUNCTIONS]++++++++++++++++++++++++++++++++++++
def get_current_time():
    """Get current date and time in full format"""
    return datetime.now().strftime("The current time is %H:%M:%S on %A, %B %d, %Y.")

def get_current_date():
    """Get current date only"""
    return datetime.now().strftime("Today is %A, %B %d, %Y.")

def get_current_time_simple():
    """Get simple time format"""
    return datetime.now().strftime("%H:%M:%S")

def detect_time_question(message):
    """Detect if user is asking about time/date"""
    time_keywords = [
        'time', 'giờ', 'mấy giờ', 'what time', 'current time',
        'date', 'ngày', 'hôm nay', 'today', 'what date',
        'now', 'bây giờ', 'hiện tại', 'time is it', 'thời gian'
    ]
    
    message_lower = message.lower()
    for keyword in time_keywords:
        if keyword in message_lower:
            return True
    return False

#==========================[YÊU CẦU B - HỖ TRỢ PHÂN TÍCH DỮ LIỆU VÀ ĐƯA RA KẾT QUẢ]================================= 

#++++++++++++++++[CLASS XỬ LÝ VÀ PHÂN TÍCH DỮ LIỆU NHÂN VIÊN]++++++++++++++++++++++++++++++++++++
class EmployeeAnalyzer:
    """Phân tích dữ liệu nhân viên với ML-like predictions"""
    
    def __init__(self, data_path: str):
        #++++++++++++++++[KHỞI TẠO CÁC THUỘC TÍNH BAN ĐẦU]++++++++++++++++++++++++++++++++++++
        self.data_path = data_path
        self.employees = []
        self.is_loaded = False
        
    #++++++++++++++++[FUNCTION TẢI VÀ XỬ LÝ DỮ LIỆU TỪ CSV]++++++++++++++++++++++++++++++++++++
    def load_data(self):
        """Tải dữ liệu từ CSV"""
        try:
            with open(self.data_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.employees = list(reader)
                
            # Convert numeric fields
            for emp in self.employees:
                emp['employee_id'] = int(emp['employee_id'])  # ADD THIS LINE
                emp['salary'] = int(emp['salary'])
                emp['years_of_experience'] = int(emp['years_of_experience'])
                emp['performance_score'] = int(emp['performance_score'])
                emp['projects_completed'] = int(emp['projects_completed'])
                emp['work_from_home_days'] = int(emp['work_from_home_days'])
                emp['attendance_rate'] = float(emp['attendance_rate'])
                emp['resignation_risk'] = int(emp['resignation_risk'])
                
            self.is_loaded = True
            return {
                "status": "success",
                "message": f"Đã tải {len(self.employees)} nhân viên",
                "data_info": {
                    "rows": len(self.employees),
                    "departments": list(set(emp['department'] for emp in self.employees))
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi tải dữ liệu: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION PHÂN TÍCH TỔNG QUAN DỮ LIỆU NHÂN VIÊN]++++++++++++++++++++++++++++++++++++
    def analyze_employee_data(self) -> Dict[str, Any]:
        """Phân tích tổng quan dữ liệu nhân viên"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[XỬ LÝ PHÂN TÍCH THEO PHÒNG BAN]++++++++++++++++++++++++++++++++++++
            # Department analysis
            dept_count = {}
            dept_salary = {}
            dept_performance = {}
            
            for emp in self.employees:
                dept = emp['department']
                if dept not in dept_count:
                    dept_count[dept] = 0
                    dept_salary[dept] = []
                    dept_performance[dept] = []
                    
                dept_count[dept] += 1
                dept_salary[dept].append(emp['salary'])
                dept_performance[dept].append(emp['performance_score'])
            
            # Calculate averages
            avg_salary_by_dept = {}
            avg_performance_by_dept = {}
            for dept, salaries in dept_salary.items():
                avg_salary_by_dept[dept] = sum(salaries) / len(salaries)
                avg_performance_by_dept[dept] = sum(dept_performance[dept]) / len(dept_performance[dept])
            
            # Overall statistics
            all_salaries = [emp['salary'] for emp in self.employees]
            all_experience = [emp['years_of_experience'] for emp in self.employees]
            all_performance = [emp['performance_score'] for emp in self.employees]
            
            # Use RISK ANALYSIS ALGORITHM instead of resignation_risk column
            high_risk_count = 0
            for emp in self.employees:
                risk_analysis = self.analyze_resignation_risk_auto(emp)
                if risk_analysis['risk_prediction'] == 1:
                    high_risk_count += 1
            
            analysis = {
                "total_employees": len(self.employees),
                "departments": dept_count,
                "avg_salary_by_dept": avg_salary_by_dept,
                "avg_performance_by_dept": avg_performance_by_dept,
                "avg_experience": sum(all_experience) / len(all_experience),
                "avg_performance": sum(all_performance) / len(all_performance),
                "resignation_risk_stats": {
                    "high_risk": high_risk_count,
                    "low_risk": len(self.employees) - high_risk_count
                },
                "salary_statistics": {
                    "min": min(all_salaries),
                    "max": max(all_salaries),
                    "mean": sum(all_salaries) / len(all_salaries),
                    "median": sorted(all_salaries)[len(all_salaries)//2]
                }
            }
            
            return {
                "status": "success",
                "analysis": analysis
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi phân tích dữ liệu: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION PHÂN TÍCH NGUY CƠ NGHỈ VIỆC TỰ ĐỘNG THEO THUẬT TOÁN PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
    def analyze_resignation_risk_auto(self, emp: Dict[str, Any]) -> Dict[str, Any]:
        """Phân tích nguy cơ nghỉ việc tự động theo thuật toán phân tích rủi ro"""
        risk_factors = []
        risk_score = 0
        
        # Tiêu chí 1: Lương thấp dưới 50000
        if emp['salary'] < 50000:
            risk_factors.append(f"Lương thấp: ${emp['salary']:,} < $50,000")
            risk_score += 0.4
        
        # Tiêu chí 2: Kinh nghiệm cao nhưng dự án ít hoặc WFH nhiều
        if emp['years_of_experience'] >= 3:  # Kinh nghiệm cao
            if emp['projects_completed'] < 5:
                risk_factors.append(f"Kinh nghiệm {emp['years_of_experience']} năm nhưng chỉ hoàn thành {emp['projects_completed']} dự án")
                risk_score += 0.3
            elif emp['work_from_home_days'] > 2:
                risk_factors.append(f"WFH {emp['work_from_home_days']} ngày/tuần (>2 ngày)")
                risk_score += 0.2
        
        # Tiêu chí 3: Tham dự khá nhưng hiệu suất thấp
        if emp['attendance_rate'] > 70 and emp['performance_score'] < 65:
            risk_factors.append(f"Tham dự {emp['attendance_rate']}% nhưng hiệu suất chỉ {emp['performance_score']}/100")
            risk_score += 0.3
        
        # Phân loại mức độ nguy cơ
        if risk_score >= 0.6:
            risk_level = "VERY HIGH"
            prediction = 1
        elif risk_score >= 0.4:
            risk_level = "HIGH" 
            prediction = 1
        elif risk_score >= 0.2:
            risk_level = "MEDIUM"
            prediction = 0
        else:
            risk_level = "LOW"
            prediction = 0
            
        return {
            "employee_id": emp['employee_id'],
            "risk_prediction": prediction,
            "risk_level": risk_level,
            "risk_probability": min(risk_score, 1.0),
            "risk_factors": risk_factors,
            "original_risk": emp['resignation_risk'],  # So sánh với dữ liệu gốc
            "employee_summary": {
                "salary": emp['salary'],
                "experience": emp['years_of_experience'],
                "projects": emp['projects_completed'],
                "wfh_days": emp['work_from_home_days'],
                "attendance": emp['attendance_rate'],
                "performance": emp['performance_score']
            }
        }

    #==========================[YÊU CẦU C - THỰC HIỆN TÁC VỤ PHÂN LOẠI, DỰ ĐOÁN]================================= 
    
    #++++++++++++++++[FUNCTION DỰ ĐOÁN NGUY CƠ NGHỈ VIỆC THEO THUẬT TOÁN PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
    def predict_employee_risk(self, years_exp: int, performance: int,
                             projects: int, wfh_days: int, attendance: float, 
                             department: str) -> Dict[str, Any]:
        """Dự đoán nguy cơ nghỉ việc theo thuật toán phân tích rủi ro (không dùng cột resignation_risk)"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[TÍNH TOÁN LƯƠNG DỰ ĐOÁN]++++++++++++++++++++++++++++++++++++
            # Predict salary based on experience and performance
            base_salary = {
                "IT": 70000,
                "Sales": 55000,
                "Marketing": 53000,
                "HR": 47000
            }.get(department, 50000)
            
            predicted_salary = base_salary + (years_exp * 2000) + ((performance - 70) * 300)
            predicted_salary = max(predicted_salary, 40000)  # minimum salary
            
            #++++++++++++++++[ÁP DỤNG THUẬT TOÁN PHÂN TÍCH NGUY CƠ PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
            # Tạo object nhân viên giả để phân tích
            temp_employee = {
                'employee_id': 'PREDICTED',
                'salary': predicted_salary,
                'years_of_experience': years_exp,
                'projects_completed': projects,
                'work_from_home_days': wfh_days,
                'attendance_rate': attendance,
                'performance_score': performance,
                'resignation_risk': 0  # Không sử dụng
            }
            
            # Sử dụng thuật toán phân tích mới
            risk_analysis = self.analyze_resignation_risk_auto(temp_employee)
            
            return {
                "status": "success",
                "resignation_risk": {
                    "prediction": risk_analysis['risk_prediction'],
                    "probability": risk_analysis['risk_probability'],
                    "risk_level": risk_analysis['risk_level']
                },
                "risk_factors": risk_analysis['risk_factors'],
                "predicted_salary": predicted_salary,
                "employee_profile": {
                    "years_of_experience": years_exp,
                    "performance_score": performance,
                    "projects_completed": projects,
                    "work_from_home_days": wfh_days,
                    "attendance_rate": attendance,
                    "department": department
                },
                "algorithm_note": "Sử dụng thuật toán phân tích rủi ro thay vì cột resignation_risk"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi dự đoán: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION PHÂN TÍCH TẤT CẢ NHÂN VIÊN VỚI THUẬT TOÁN PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
    def analyze_all_employees_with_new_algorithm(self) -> Dict[str, Any]:
        """Phân tích tất cả nhân viên với thuật toán phân tích rủi ro"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            predicted_high_risk = []
            predicted_low_risk = []
            algorithm_vs_original = {
                "matches": 0,
                "differences": 0,
                "details": []
            }
            
            for emp in self.employees:
                # Phân tích với thuật toán phân tích rủi ro
                risk_analysis = self.analyze_resignation_risk_auto(emp)
                
                # So sánh với dữ liệu gốc
                original_risk = emp['resignation_risk']
                predicted_risk = risk_analysis['risk_prediction']
                
                if original_risk == predicted_risk:
                    algorithm_vs_original["matches"] += 1
                else:
                    algorithm_vs_original["differences"] += 1
                    algorithm_vs_original["details"].append({
                        "employee_id": emp['employee_id'],
                        "original": "HIGH" if original_risk == 1 else "LOW",
                        "predicted": risk_analysis['risk_level'],
                        "factors": risk_analysis['risk_factors']
                    })
                
                # Phân loại theo dự đoán thuật toán phân tích rủi ro
                if predicted_risk == 1:
                    predicted_high_risk.append(risk_analysis)
                else:
                    predicted_low_risk.append(risk_analysis)
            
            return {
                "status": "success",
                "algorithm_analysis": {
                    "total_employees": len(self.employees),
                    "predicted_high_risk": len(predicted_high_risk),
                    "predicted_low_risk": len(predicted_low_risk),
                    "accuracy_vs_original": {
                        "matches": algorithm_vs_original["matches"],
                        "differences": algorithm_vs_original["differences"],
                        "accuracy_rate": algorithm_vs_original["matches"] / len(self.employees) * 100
                    }
                },
                "predicted_high_risk_employees": predicted_high_risk,
                "predicted_low_risk_employees": predicted_low_risk,
                "comparison_details": algorithm_vs_original["details"]
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi phân tích: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION LẤY DANH SÁCH NHÂN VIÊN NGUY CƠ CAO (CŨ)]++++++++++++++++++++++++++++++++++++
    def get_high_risk_employees(self) -> Dict[str, Any]:
        """Lấy danh sách nhân viên có nguy cơ nghỉ việc cao"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[PHÂN LOẠI NHÂN VIÊN THEO THUẬT TOÁN PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
            high_risk_employees = []
            low_risk_employees = []
            
            for emp in self.employees:
                # Use RISK ANALYSIS ALGORITHM for risk assessment
                risk_analysis = self.analyze_resignation_risk_auto(emp)
                
                emp_info = {
                    "employee_id": emp['employee_id'],
                    "department": emp['department'],
                    "salary": emp['salary'],
                    "years_of_experience": emp['years_of_experience'],
                    "performance_score": emp['performance_score'],
                    "attendance_rate": emp['attendance_rate'],
                    "risk_level": risk_analysis['risk_level'],
                    "risk_factors": risk_analysis['risk_factors'],
                    "risk_probability": risk_analysis['risk_probability']
                }
                
                if risk_analysis['risk_prediction'] == 1:
                    high_risk_employees.append(emp_info)
                else:
                    low_risk_employees.append(emp_info)
            
            return {
                "status": "success",
                "high_risk_employees": high_risk_employees,
                "low_risk_employees": low_risk_employees,
                "summary": {
                    "total_high_risk": len(high_risk_employees),
                    "total_low_risk": len(low_risk_employees),
                    "high_risk_percentage": len(high_risk_employees) / len(self.employees) * 100
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi lấy danh sách: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION TÌM KIẾM NHÂN VIÊN THEO ID]++++++++++++++++++++++++++++++++++++
    def find_employee_by_id(self, employee_id: int) -> Dict[str, Any]:
        """Tìm thông tin nhân viên theo ID"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[TÌM KIẾM TRONG DANH SÁCH NHÂN VIÊN]++++++++++++++++++++++++++++++++++++
            for emp in self.employees:
                if emp['employee_id'] == employee_id:
                    return {
                        "status": "success",
                        "employee": emp
                    }
            
            return {
                "status": "error",
                "message": f"Không tìm thấy nhân viên ID: {employee_id}"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi tìm kiếm: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION LẤY TẤT CẢ NHÂN VIÊN VỚI THÔNG TIN CƠ BẢN]++++++++++++++++++++++++++++++++++++
    def get_all_employees(self) -> Dict[str, Any]:
        """Lấy danh sách tất cả nhân viên với thông tin cơ bản"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[TẠO DANH SÁCH TÓM TẮT THÔNG TIN NHÂN VIÊN VỚI THUẬT TOÁN PHÂN TÍCH RỦI RO]++++++++++++++++++++++++++++++++++++
            all_employees = []
            for emp in self.employees:
                # Use RISK ANALYSIS ALGORITHM for risk assessment
                risk_analysis = self.analyze_resignation_risk_auto(emp)
                
                emp_summary = {
                    "employee_id": emp['employee_id'],
                    "department": emp['department'],
                    "salary": emp['salary'],
                    "years_of_experience": emp['years_of_experience'],
                    "performance_score": emp['performance_score'],
                    "risk_prediction": risk_analysis['risk_prediction'],
                    "risk_level": risk_analysis['risk_level'],
                    "risk_probability": risk_analysis['risk_probability']
                }
                all_employees.append(emp_summary)
            
            # Sort by employee_id for easy reading
            all_employees.sort(key=lambda x: x['employee_id'])
            
            return {
                "status": "success",
                "employees": all_employees,
                "total_count": len(all_employees),
                "summary": {
                    "departments": list(set(emp['department'] for emp in self.employees)),
                    "id_range": {
                        "min": min(emp['employee_id'] for emp in self.employees),
                        "max": max(emp['employee_id'] for emp in self.employees)
                    }
                }
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi lấy danh sách: {str(e)}"
            }
    
    def get_employee_ids_only(self) -> Dict[str, Any]:
        """Lấy chỉ danh sách ID của tất cả nhân viên"""
        if not self.is_loaded:
            return {
                "status": "error", 
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            employee_ids = sorted([emp['employee_id'] for emp in self.employees])
            
            return {
                "status": "success",
                "employee_ids": employee_ids,
                "total_count": len(employee_ids),
                "id_range": f"{min(employee_ids)} - {max(employee_ids)}"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi lấy ID: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION LẤY TOÀN BỘ DATABASE DƯỚI DẠNG BẢNG]++++++++++++++++++++++++++++++++++++
    def get_full_database_table(self) -> Dict[str, Any]:
        """Lấy toàn bộ thông tin của database như một bảng hoàn chỉnh"""
        if not self.is_loaded:
            return {
                "status": "error",
                "message": "Chưa tải dữ liệu"
            }
        
        try:
            #++++++++++++++++[TẠO BẢNG DỮ LIỆU HOÀN CHỈNH VỚI TẤT CẢ COLUMNS]++++++++++++++++++++++++++++++++++++
            full_data = []
            for emp in self.employees:
                # Bao gồm TẤT CẢ fields từ CSV
                complete_record = {
                    "employee_id": emp['employee_id'],
                    "department": emp['department'], 
                    "salary": emp['salary'],
                    "years_of_experience": emp['years_of_experience'],
                    "performance_score": emp['performance_score'],
                    "projects_completed": emp['projects_completed'],
                    "work_from_home_days": emp['work_from_home_days'],
                    "attendance_rate": emp['attendance_rate'],
                    "resignation_risk": emp['resignation_risk']
                }
                full_data.append(complete_record)
            
            # Sort by employee_id
            full_data.sort(key=lambda x: x['employee_id'])
            
            return {
                "status": "success",
                "database_table": full_data,
                "total_records": len(full_data),
                "columns": [
                    "employee_id", "department", "salary", "years_of_experience",
                    "performance_score", "projects_completed", 
                    "work_from_home_days", "attendance_rate", "resignation_risk"
                ]
            }
            
        except Exception as e:
            return {
                "status": "error", 
                "message": f"Lỗi khi lấy database: {str(e)}"
            }

#==========================[NHIỆM VỤ 1 - PHÁT TRIỂN CHATBOT AI SỬ DỤNG GOOGLE API]================================= 

#++++++++++++++++[CLASS CHÍNH CHATBOT AI QUẢN LÝ]++++++++++++++++++++++++++++++++++++
class AIManagementChatbot:
    """AI Management Chatbot với tính năng hoàn chỉnh"""
    
    def __init__(self, api_key: str, database_path: str):
        #++++++++++++++++[CẤU HÌNH GOOGLE GEMINI AI API]++++++++++++++++++++++++++++++++++++
        # Configure API
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        
        #==========================[NHIỆM VỤ 2 - MÔ HÌNH ML VÀ ĐƯỜNG DẪN DỮ LIỆU]================================= 
        # Initialize employee analyzer
        self.employee_analyzer = EmployeeAnalyzer(database_path)
        
        # Conversation history
        self.conversation_history = []
        
        #==========================[NHIỆM VỤ 3 - TÍNH NĂNG TRỢ LÝ VỚI FUNCTION CALLING (2+ HÀM)]================================= 
        #++++++++++++++++[ĐĂNG KÝ TẤT CẢ CÁC FUNCTION CHATBOT CÓ THỂ GỌI]++++++++++++++++++++++++++++++++++++
        # Available functions
        self.available_functions = {
            "analyze_employee_data": self.employee_analyzer.analyze_employee_data,
            "predict_employee_risk": self.employee_analyzer.predict_employee_risk,
            "get_data_insights": self._get_data_insights,
            "generate_report": self._generate_report,
            "get_high_risk_employees": self.employee_analyzer.get_high_risk_employees,
            "find_employee_by_id": self.employee_analyzer.find_employee_by_id,
            "get_all_employees": self.employee_analyzer.get_all_employees,
            "get_employee_ids_only": self.employee_analyzer.get_employee_ids_only,
            "get_full_database_table": self.employee_analyzer.get_full_database_table,
            "analyze_all_employees_with_new_algorithm": self.employee_analyzer.analyze_all_employees_with_new_algorithm,
            "google_search": self._google_search,
            # TIME ASSISTANT FUNCTIONS
            "get_current_time": lambda: {"status": "success", "time": get_current_time()},
            "get_current_date": lambda: {"status": "success", "date": get_current_date()},
            "get_current_time_simple": lambda: {"status": "success", "time": get_current_time_simple()}
        }
        
        #++++++++++++++++[SYSTEM PROMPT - ĐỊNH HƯỚNG CHO AI CHATBOT]++++++++++++++++++++++++++++++++++++
        # System prompt
        self.system_prompt = """
        You are an AI Management Assistant specialized in helping with employee management and data analysis.
        
        Your capabilities:
        1. Natural conversation in English and Vietnamese
        2. Employee data analysis using ADVANCED RISK ANALYSIS ALGORITHM (default)
        3. Management advice and recommendations
        4. Employee risk prediction using ONLY RISK ANALYSIS ALGORITHM (never use resignation_risk column)
        5. Professional and helpful responses
        
        CRITICAL RULES:
        - ALWAYS use ONLY the real database data provided in each conversation
        - NEVER invent, hallucinate, or create fake employee information
        - NEVER use numbers or employee details not in the actual database
        - When asked about employees, reference only the actual employee IDs provided
        - Answer in the same language the user asks (Vietnamese/English)
        - ALWAYS use RISK ANALYSIS ALGORITHM (resignation_risk column is ignored)
        - ALL risk assessments use the 4-criteria algorithm automatically
        
        Available functions:
        - analyze_employee_data(): Get comprehensive employee analytics using RISK ANALYSIS ALGORITHM
        - predict_employee_risk(years_exp, performance, projects, wfh_days, attendance, department): Predict resignation risk using risk analysis algorithm
        - analyze_all_employees_with_new_algorithm(): Analyze all employees with risk analysis algorithm
        - get_data_insights(): Quick data insights using RISK ANALYSIS ALGORITHM
        - generate_report(): Create management reports with RISK ANALYSIS ALGORITHM
        - get_high_risk_employees(): Get detailed list of high-risk employees with IDs using RISK ANALYSIS ALGORITHM (resignation_risk column ignored)
        - find_employee_by_id(employee_id): Find specific employee information by ID with RISK ANALYSIS ALGORITHM risk assessment
        - get_all_employees(): Get complete list of all employees with details using RISK ANALYSIS ALGORITHM
        - get_employee_ids_only(): Get simple list of all employee IDs
        - get_full_database_table(): Get complete database table with all columns and data
        - google_search(query): Search Google for general knowledge questions
        - get_current_time(): Get current date and time
        - get_current_date(): Get current date only
        
        ENHANCED CONVERSATIONAL CAPABILITIES:
        - Can answer general questions using Google Search when not about employee management
        - Provides accurate current time and date information when asked
        - Seamlessly switches between employee data analysis, time queries, and general conversation
        - Maintains natural conversation flow in both Vietnamese and English
        
        RISK ANALYSIS ALGORITHM CRITERIA (ALWAYS USED):
        1. Salary < $50,000 = High Risk
        2. High experience (3+ years) + Low projects (<5) = High Risk  
        3. High experience (3+ years) + High WFH (>2 days) = Medium Risk
        4. Good attendance (>70%) + Poor performance (<65) = High Risk
        
        IMPORTANT: The resignation_risk column in database is NEVER used. All risk assessments use the RISK ANALYSIS ALGORITHM above.
        
        Always be professional, helpful, and provide actionable insights using ONLY real data and RISK ANALYSIS ALGORITHM.
        """
    
    #++++++++++++++++[FUNCTION KHỞI TẠO CHATBOT VÀ TẢI DỮ LIỆU]++++++++++++++++++++++++++++++++++++
    def initialize(self):
        """Khởi tạo chatbot"""
        print("Initializing AI Management Chatbot...")
        
        #++++++++++++++++[TẢI DỮ LIỆU NHÂN VIÊN TỪ CSV]++++++++++++++++++++++++++++++++++++
        # Load employee data
        result = self.employee_analyzer.load_data()
        if result["status"] == "success":
            print(f"{result['message']}")
        else:
            print(f"{result['message']}")
        
        print("Chatbot ready!")
    
    #++++++++++++++++[FUNCTION LẤY INSIGHTS TỪ DỮ LIỆU]++++++++++++++++++++++++++++++++++++
    def _get_data_insights(self) -> Dict[str, Any]:
        """Function để lấy insights từ dữ liệu"""
        return self.employee_analyzer.analyze_employee_data()
    
    #++++++++++++++++[FUNCTION TẠO BÁO CÁO QUẢN LÝ CHI TIẾT]++++++++++++++++++++++++++++++++++++
    def _google_search(self, query: str, num_results: int = 3) -> Dict[str, Any]:
        """Tìm kiếm Google cho câu hỏi general knowledge"""
        try:
            if search is None:
                return {
                    "status": "error",
                    "message": "Google search library not installed"
                }
            
            search_results = []
            try:
                # Tìm kiếm với Google
                for i, url in enumerate(search(query, num_results=num_results, stop=num_results, pause=2)):
                    try:
                        # Lấy title từ trang web
                        response = requests.get(url, timeout=5)
                        if response.status_code == 200:
                            # Extract title from HTML (simple approach)
                            title_start = response.text.find('<title>')
                            title_end = response.text.find('</title>')
                            if title_start != -1 and title_end != -1:
                                title = response.text[title_start+7:title_end].strip()
                            else:
                                title = "No title found"
                        else:
                            title = "Unable to fetch title"
                    except:
                        title = "Unable to fetch title"
                    
                    search_results.append({
                        "title": title,
                        "url": url
                    })
            except Exception as e:
                return {
                    "status": "error",
                    "message": f"Search failed: {str(e)}"
                }
            
            return {
                "status": "success",
                "query": query,
                "results": search_results
            }
            
        except Exception as e:
            return {
                "status": "error",
                "message": f"Google search error: {str(e)}"
            }
    
    def _generate_report(self, report_type: str = "general") -> Dict[str, Any]:
        """Function tạo báo cáo"""
        try:
            #++++++++++++++++[LẤY DỮ LIỆU PHÂN TÍCH VÀ TẠO BÁO CÁO]++++++++++++++++++++++++++++++++++++
            analysis = self.employee_analyzer.analyze_employee_data()
            if analysis["status"] == "success":
                data = analysis["analysis"]
                
                report = {
                    "report_type": report_type,
                    "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "summary": {
                        "total_employees": data["total_employees"],
                        "departments": len(data["departments"]),
                        "avg_salary": data["salary_statistics"]["mean"],
                        "high_risk_employees": data["resignation_risk_stats"]["high_risk"]
                    },
                    "department_breakdown": data["departments"],
                    "salary_analysis": data["salary_statistics"],
                    "recommendations": [
                        "Focus on high-risk employees for retention programs",
                        "Consider salary adjustments in underperforming departments",
                        "Implement training programs to improve performance scores",
                        "Regular check-ins with department managers"
                    ]
                }
                
                return {
                    "status": "success",
                    "report": report
                }
            else:
                return analysis
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi tạo báo cáo: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION GỌI CÁC HÀM KHÁC TRONG CHATBOT]++++++++++++++++++++++++++++++++++++
    def call_function(self, function_name: str, **kwargs) -> Dict[str, Any]:
        """Gọi function và trả về kết quả"""
        #++++++++++++++++[KIỂM TRA VÀ THỰC HIỆN GỌI HÀM]++++++++++++++++++++++++++++++++++++
        if function_name not in self.available_functions:
            return {
                "status": "error",
                "message": f"Function '{function_name}' không tồn tại"
            }
        
        try:
            result = self.available_functions[function_name](**kwargs)
            return result
        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi khi gọi function: {str(e)}"
            }
    
    #++++++++++++++++[FUNCTION PHÂN TÍCH NHÂN VIÊN VÀ TẠO RESPONSE]++++++++++++++++++++++++++++++++++++
    def analyze_employees(self) -> str:
        """Phân tích dữ liệu nhân viên"""
        #++++++++++++++++[LẤY DỮ LIỆU PHÂN TÍCH VÀ FORMAT THÀNH RESPONSE]++++++++++++++++++++++++++++++++++++
        result = self.employee_analyzer.analyze_employee_data()
        
        if result["status"] == "success":
            data = result["analysis"]
            
            response = f"""
EMPLOYEE ANALYSIS REPORT (RISK ANALYSIS ALGORITHM)

Total Employees: {data['total_employees']}

Department Breakdown:
"""
            for dept, count in data['departments'].items():
                avg_sal = data['avg_salary_by_dept'][dept]
                avg_perf = data['avg_performance_by_dept'][dept]
                response += f"   • {dept}: {count} employees (Avg Salary: ${avg_sal:,.0f}, Avg Performance: {avg_perf:.1f})\n"
            
            response += f"""
Overall Salary Statistics:
   • Average: ${data['salary_statistics']['mean']:,.0f}
   • Median: ${data['salary_statistics']['median']:,.0f}
   • Range: ${data['salary_statistics']['min']:,.0f} - ${data['salary_statistics']['max']:,.0f}

Performance & Experience:
   • Average Experience: {data['avg_experience']:.1f} years
   • Average Performance: {data['avg_performance']:.1f}/100

Resignation Risk:
   • High Risk: {data['resignation_risk_stats']['high_risk']} employees
   • Low Risk: {data['resignation_risk_stats']['low_risk']} employees

Key Insights:
   • {data['resignation_risk_stats']['high_risk']/data['total_employees']*100:.1f}% of employees are at high risk
   • Most employees are in {max(data['departments'], key=data['departments'].get)} department
   • Consider retention strategies for high-risk employees
"""
            return response
        else:
            return f"Error analyzing data: {result['message']}"
    
    #++++++++++++++++[FUNCTION XỬ LÝ TIN NHẮN TỪ USER VỚI AI]++++++++++++++++++++++++++++++++++++
    def process_message(self, user_message: str) -> str:
        """Xử lý tin nhắn từ user - LUÔN SỬ DỤNG DỮ LIỆU THỰC"""
        try:
            #++++++++++++++++[LƯU TIN NHẮN VÀO LỊCH SỬ HỘI THOẠI]++++++++++++++++++++++++++++++++++++
            # Add to history
            self.conversation_history.append(f"User: {user_message}")
            
            # ===== KIỂM TRA CÂU HỎI VỀ THỜI GIAN TRƯỚC =====
            if detect_time_question(user_message):
                current_time = get_current_time()
                ai_context = f"""
                {self.system_prompt}
                
                User asked about current time/date: {user_message}
                Current time information: {current_time}
                
                Please provide a natural, friendly response about the current time/date in the same language the user asked.
                Be conversational and helpful.
                """
                
                response = self.model.generate_content(ai_context)
                ai_response = response.text
                
                # Add response to history
                self.conversation_history.append(f"Assistant: {ai_response}")
                
                # Limit history
                if len(self.conversation_history) > 20:
                    self.conversation_history = self.conversation_history[-20:]
                
                return ai_response
            
            #++++++++++++++++[TẢI DỮ LIỆU THỰC TỪ DATABASE CHO AI]++++++++++++++++++++++++++++++++++++
            # ===== LUÔN LUÔN LOAD DỮ LIỆU THỰC TRƯỚC KHI TRẢ LỜI =====
            # Lấy tất cả dữ liệu thực từ database để AI biết
            database_result = self.call_function("get_full_database_table")
            real_data_context = ""
            
            if database_result["status"] == "success":
                data = database_result["database_table"]
                real_data_context = f"""
REAL DATABASE DATA (Use ONLY this data to answer):
Total employees: {len(data)}
Department breakdown: {len(set(emp['department'] for emp in data))} departments

HIGH-RISK EMPLOYEES (resignation_risk = 1):
"""
                high_risk_employees = [emp for emp in data if emp['resignation_risk'] == 1]
                for emp in high_risk_employees:
                    real_data_context += f"- ID {emp['employee_id']}: {emp['department']}, Performance: {emp['performance_score']}/100\n"
                
                real_data_context += f"\nLOW-RISK EMPLOYEES: {len([emp for emp in data if emp['resignation_risk'] == 0])}"
                
                real_data_context += f"\nALL EMPLOYEE IDs: {', '.join(str(emp['employee_id']) for emp in data)}"
                
                real_data_context += "\nDEPARTMENT SUMMARY:\n"
                dept_count = {}
                for emp in data:
                    dept = emp['department']
                    dept_count[dept] = dept_count.get(dept, 0) + 1
                for dept, count in dept_count.items():
                    real_data_context += f"- {dept}: {count} employees\n"
            else:
                real_data_context = "Error loading database data."
            
            # Check for specific data requests first
            if any(keyword in user_message.lower() for keyword in ['analyze', 'employee data', 'statistics', 'report']):
                analysis = self.analyze_employees()
                ai_context = f"""
                {self.system_prompt}
                
                {real_data_context}
                
                User asked about employee analysis. Here's the data:
                {analysis}
                
                User message: {user_message}
                
                IMPORTANT: Use ONLY the real database data provided above. Do NOT invent or hallucinate any numbers or employee information.
                """
                
                response = self.model.generate_content(ai_context)
                ai_response = response.text
                
            elif any(keyword in user_message.lower() for keyword in ['high risk', 'high-risk', 'risky employees', 'employee id', 'who are', 'nguy cơ', 'nghi việc', 'bao nhiêu', 'có bao nhiêu']):
                # Get high-risk employees with IDs
                risk_result = self.call_function("get_high_risk_employees")
                if risk_result["status"] == "success":
                    high_risk = risk_result["high_risk_employees"]
                    risk_info = f"High-Risk Employees:\n"
                    for emp in high_risk:
                        risk_info += f"- Employee ID {emp['employee_id']}: {emp['department']} department, Performance: {emp['performance_score']}/100\n"
                    
                    ai_context = f"""
                    {self.system_prompt}
                    
                    {real_data_context}
                    
                    User asked about high-risk employees. Here are the specific details:
                    {risk_info}
                    
                    User message: {user_message}
                    
                    IMPORTANT: Use ONLY the real database data provided above. Answer in Vietnamese if asked in Vietnamese.
                    """
                else:
                    ai_context = f"{self.system_prompt}\n\n{real_data_context}\n\nUser message: {user_message}\n\nError getting high-risk data: {risk_result['message']}"
                
                response = self.model.generate_content(ai_context)
                ai_response = response.text
                
            elif any(keyword in user_message.lower() for keyword in ['all employees', 'all staff', 'employee list', 'all ids', 'employee ids', 'list all', 'tất cả nhân viên', 'danh sách nhân viên']):
                # Get all employees or just IDs based on request
                if any(id_word in user_message.lower() for id_word in ['ids', 'id only', 'just ids', 'only ids']):
                    result = self.call_function("get_employee_ids_only") 
                    if result["status"] == "success":
                        ids = result["employee_ids"]
                        ids_info = f"All Employee IDs ({result['total_count']} total): {', '.join(map(str, ids))}"
                    else:
                        ids_info = f"Error getting IDs: {result['message']}"
                    
                    ai_context = f"""
                    {self.system_prompt}
                    
                    {real_data_context}
                    
                    User asked for employee IDs. Here they are:
                    {ids_info}
                    
                    User message: {user_message}
                    
                    IMPORTANT: Use ONLY the real database data provided above.
                    """
                else:
                    result = self.call_function("get_all_employees")
                    if result["status"] == "success":
                        employees = result["employees"]
                        emp_info = f"All Employees ({result['total_count']} total):\n"
                        for emp in employees:
                            risk_status = "HIGH RISK" if emp['resignation_risk'] == 1 else "Low risk"
                            emp_info += f"- ID {emp['employee_id']}: {emp['department']} - Performance {emp['performance_score']}/100 - {risk_status}\n"
                    else:
                        emp_info = f"Error getting employees: {result['message']}"
                    
                    ai_context = f"""
                    {self.system_prompt}
                    
                    {real_data_context}
                    
                    User asked for all employees. Here's the complete list:
                    {emp_info}
                    
                    User message: {user_message}
                    
                    IMPORTANT: Use ONLY the real database data provided above.
                    """
                
                response = self.model.generate_content(ai_context)
                ai_response = response.text
                
            elif any(keyword in user_message.lower() for keyword in ['database', 'full table', 'complete table', 'all data', 'entire database', 'show table']):
                # Get complete database table
                result = self.call_function("get_full_database_table")
                if result["status"] == "success":
                    data = result["database_table"]
                    table_info = f"Complete Employee Database ({result['total_records']} records):\n\n"
                    table_info += "ID | Department | Salary | Experience | Performance | Training | Projects | WFH Days | Attendance | Risk\n"
                    table_info += "-" * 90 + "\n"
                    
                    for emp in data:
                        table_info += (f"{emp['employee_id']} | {emp['department']} | "
                                     f"${emp['salary']:,} | {emp['years_of_experience']} years | "
                                     f"{emp['performance_score']}/100 | "
                                     f"{emp['projects_completed']} | {emp['work_from_home_days']} | "
                                     f"{emp['attendance_rate']}% | "
                                     f"{'HIGH' if emp['resignation_risk'] == 1 else 'LOW'}\n")
                    
                    ai_context = f"""
                    {self.system_prompt}
                    
                    User asked for the complete database table. Here's all the data:
                    {table_info}
                    
                    User message: {user_message}
                    
                    Please provide a natural response with the complete table data and any insights.
                    """
                else:
                    ai_context = f"{self.system_prompt}\n\nUser message: {user_message}\n\nError getting database: {result['message']}"
                
                response = self.model.generate_content(ai_context)
                ai_response = response.text
                
            else:
                # ===== PHÂN BIỆT GENERAL QUESTIONS VÀ EMPLOYEE QUESTIONS =====
                
                # Từ khóa liên quan đến quản lý nhân viên
                employee_keywords = [
                    'employee', 'nhân viên', 'staff', 'worker', 'personnel', 'hr',
                    'salary', 'lương', 'performance', 'hiệu suất', 'department', 'phòng ban',
                    'risk', 'rủi ro', 'management', 'quản lý', 'company', 'công ty',
                    'office', 'văn phòng', 'work', 'làm việc', 'job', 'nghề nghiệp',
                    'resignation', 'nghỉ việc', 'quit', 'leave', 'turnover'
                ]
                
                # Kiểm tra xem có phải câu hỏi về nhân viên không
                is_employee_question = any(keyword in user_message.lower() for keyword in employee_keywords)
                
                if is_employee_question:
                    # ===== XỬ LÝ CÂU HỎI VỀ NHÂN VIÊN =====
                    ai_context = f"""
                    {self.system_prompt}
                    
                    {real_data_context}
                    
                    Conversation history:
                    {chr(10).join(self.conversation_history[-5:])}
                    
                    User message: {user_message}
                    
                    CRITICAL INSTRUCTIONS:
                    1. Use ONLY the real database data provided above
                    2. NEVER invent or hallucate employee information
                    3. If asked about employees, refer to the actual IDs and data shown
                    4. Total employees = {len(database_result.get('database_table', []))} ONLY
                    5. High-risk employees = {len([emp for emp in database_result.get('database_table', []) if emp['resignation_risk'] == 1])} ONLY
                    6. Answer in Vietnamese if user writes in Vietnamese
                    7. Always base your response on the REAL DATABASE DATA above
                    
                    Please respond naturally and professionally as an AI management assistant using only real data.
                    """
                    
                    response = self.model.generate_content(ai_context)
                    ai_response = response.text
                    
                else:
                    # ===== XỬ LÝ CÂU HỎI GENERAL (GOOGLE SEARCH) =====
                    try:
                        # Thực hiện Google Search
                        search_result = self._google_search(user_message, num_results=3)
                        
                        if search_result["status"] == "success":
                            search_info = f"\nGoogle Search Results for: {user_message}\n"
                            for i, result in enumerate(search_result["results"], 1):
                                search_info += f"{i}. {result['title']}\n   URL: {result['url']}\n\n"
                        else:
                            search_info = f"\nGoogle Search failed: {search_result['message']}\n"
                        
                        # Tạo context cho general conversation với search results
                        general_context = f"""
                        You are an AI Management Assistant, but you can also have general conversations.
                        
                        The user asked a general question (not about employee management): {user_message}
                        
                        {search_info if search_result["status"] == "success" else ""}
                        
                        Conversation history:
                        {chr(10).join(self.conversation_history[-5:])}
                        
                        INSTRUCTIONS:
                        1. Answer the user's general question naturally and helpfully
                        2. Use the search results above if available to provide accurate information
                        3. Answer in Vietnamese if user writes in Vietnamese, English if user writes in English
                        4. Be conversational and friendly while remaining professional
                        5. If search results are not available, use your general knowledge but mention the limitation
                        6. You can still offer to help with employee management topics if relevant
                        
                        Please provide a natural, helpful response.
                        """
                        
                        response = self.model.generate_content(general_context)
                        ai_response = response.text
                        
                    except Exception as e:
                        # Fallback nếu Google Search lỗi
                        fallback_context = f"""
                        You are an AI Management Assistant who can have general conversations.
                        
                        User asked: {user_message}
                        
                        I couldn't search for current information, but please answer based on your general knowledge.
                        Be helpful, conversational, and answer in the same language as the user.
                        Also mention that you can help with employee management and data analysis if needed.
                        """
                        
                        response = self.model.generate_content(fallback_context)
                        ai_response = response.text
            
            # Add response to history
            self.conversation_history.append(f"Assistant: {ai_response}")
            
            # Limit history
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return ai_response
            
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    #++++++++++++++++[FUNCTION GIAO DIỆN CHAT INTERACTIVE]++++++++++++++++++++++++++++++++++++
    def chat_interactive(self):
        """Chế độ chat interactive"""
        #++++++++++++++++[HIỂN THỊ MENU VÀ HƯỚNG DẪN SỬ DỤNG]++++++++++++++++++++++++++++++++++++
        print("\n" + "="*60)
        print("🤖 AI MANAGEMENT CHATBOT - INTERACTIVE MODE")
        print("="*60)
        print("Commands:")
        print("- 'quit' or 'exit': Exit")
        print("- 'analyze': Get employee data analysis")
        print("- 'predict': Predict employee resignation risk")
        print("- 'new-algorithm': Analyze all employees with RISK ANALYSIS algorithm")
        print("- 'report': Generate management report")
        print("- 'high-risk': List all high-risk employees with IDs")
        print("- 'find [ID]': Find employee by ID (e.g., 'find 103')")
        print("- 'all-employees': List all employees with details")
        print("- 'all-ids': Show just employee IDs")
        print("- 'database': Show complete database table")
        print("- 'time': Get current time and date")
        print("- Ask about TIME: 'What time is it?' or 'Mấy giờ rồi?'")
        print("- Ask general questions - I can search Google!")
        print("="*60)
        
        while True:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                print("Goodbye! Thanks for using AI Management Chatbot!")
                break
            
            elif user_input.lower() == 'analyze':
                analysis = self.analyze_employees()
                print(f"\n🤖 Assistant:\n{analysis}")
                continue
                
            elif user_input.lower() == 'predict':
                print("\nEmployee Risk Prediction")
                print("Enter employee details:")
                try:
                    years_exp = int(input("Years of experience: "))
                    performance = int(input("Performance score (0-100): "))
                    projects = int(input("Projects completed: "))
                    wfh_days = int(input("Work from home days: "))
                    attendance = float(input("Attendance rate (%): "))
                    department = input("Department (IT/Sales/HR/Marketing): ")
                    
                    result = self.call_function(
                        "predict_employee_risk",
                        years_exp=years_exp,
                        performance=performance,
                        projects=projects,
                        wfh_days=wfh_days,
                        attendance=attendance,
                        department=department
                    )
                    
                    if result["status"] == "success":
                        risk = result["resignation_risk"]
                        print(f"\nPrediction Results:")
                        print(f"   • Risk Level: {risk['risk_level']}")
                        print(f"   • Risk Probability: {risk['probability']:.2%}")
                        print(f"   • Predicted Salary: ${result['predicted_salary']:,.0f}")
                    else:
                        print(f"\nError: {result['message']}")
                        
                except ValueError:
                    print("Invalid input. Please enter numbers where required.")
                except Exception as e:
                    print(f"Error: {str(e)}")
                continue
                
            elif user_input.lower() in ['time', 'what time'] or detect_time_question(user_input):
                # Direct time response
                current_time = get_current_time()
                print(f"\n Time Assistant: {current_time}")
                continue
                
            elif user_input.lower() == 'new-algorithm':
                print("\nANALYZING ALL EMPLOYEES WITH RISK ANALYSIS ALGORITHM")
                result = self.call_function("analyze_all_employees_with_new_algorithm")
                if result["status"] == "success":
                    analysis = result["algorithm_analysis"]
                    print(f"\nAlgorithm Results:")
                    print(f"   • Total Employees: {analysis['total_employees']}")
                    print(f"   • Predicted High Risk: {analysis['predicted_high_risk']} employees")
                    print(f"   • Predicted Low Risk: {analysis['predicted_low_risk']} employees")
                    print(f"   • Algorithm Accuracy: {analysis['accuracy_vs_original']['accuracy_rate']:.1f}%")
                    print(f"   • Matches Original: {analysis['accuracy_vs_original']['matches']}")
                    print(f"   • Differences: {analysis['accuracy_vs_original']['differences']}")
                    
                    # Hiển thị nhân viên nguy cơ cao theo thuật toán phân tích rủi ro
                    high_risk = result["predicted_high_risk_employees"]
                    if high_risk:
                        print(f"\nHigh-Risk Employees (Risk Analysis Algorithm):")
                        for emp in high_risk:
                            print(f"   • ID {emp['employee_id']}: {emp['risk_level']} - Probability: {emp['risk_probability']:.2%}")
                            if emp['risk_factors']:
                                for factor in emp['risk_factors']:
                                    print(f"     - {factor}")
                    
                    # Hiển thị sự khác biệt với dữ liệu gốc
                    differences = result["comparison_details"]
                    if differences:
                        print(f"\nDifferences from Original Data:")
                        for diff in differences[:5]:  # Hiển thị 5 khác biệt đầu
                            print(f"   • ID {diff['employee_id']}: Original={diff['original']}, New={diff['predicted']}")
                            if diff['factors']:
                                print(f"     Factors: {', '.join(diff['factors'])}")
                else:
                    print(f"Error: {result['message']}")
                continue
                
            elif user_input.lower() == 'report':
                print("\nGenerating Management Report...")
                result = self.call_function("generate_report")
                if result["status"] == "success":
                    report = result["report"]
                    print(f"\nManagement Report ({report['generated_at']})")
                    print(f"   • Total Employees: {report['summary']['total_employees']}")
                    print(f"   • High-Risk Employees: {report['summary']['high_risk_employees']}")
                    print(f"   • Average Salary: ${report['summary']['avg_salary']:,.0f}")
                    print("\nRecommendations:")
                    for rec in report["recommendations"]:
                        print(f"   - {rec}")
                else:
                    print(f"Error: {result['message']}")
                continue
                
            elif user_input.lower() == 'high-risk':
                print("\nHigh-Risk Employees List")
                result = self.call_function("get_high_risk_employees")
                if result["status"] == "success":
                    high_risk = result["high_risk_employees"]
                    summary = result["summary"]
                    
                    print(f"\nSummary:")
                    print(f"   • Total High-Risk: {summary['total_high_risk']} employees")
                    print(f"   • Risk Percentage: {summary['high_risk_percentage']:.1f}%")
                    
                    print(f"\nHigh-Risk Employee Details:")
                    for emp in high_risk:
                        print(f"   • ID {emp['employee_id']}: {emp['department']} - Performance: {emp['performance_score']}, Attendance: {emp['attendance_rate']}%")
                        
                    print(f"\nLow-Risk Employees: {summary['total_low_risk']}")
                else:
                    print(f"Error: {result['message']}")
                continue
                
            elif user_input.lower().startswith('find '):
                try:
                    emp_id = int(user_input.split()[1])
                    print(f"\nFinding Employee ID: {emp_id}")
                    result = self.call_function("find_employee_by_id", employee_id=emp_id)
                    
                    if result["status"] == "success":
                        emp = result["employee"]
                        # Use RISK ANALYSIS ALGORITHM for risk assessment
                        risk_analysis = self.employee_analyzer.analyze_resignation_risk_auto(emp)
                        
                        print(f"\nEmployee Details (RISK ANALYSIS ALGORITHM):")
                        print(f"   • ID: {emp['employee_id']}")
                        print(f"   • Department: {emp['department']}")
                        print(f"   • Salary: ${emp['salary']:,}")
                        print(f"   • Experience: {emp['years_of_experience']} years")
                        print(f"   • Performance: {emp['performance_score']}/100")
                        print(f"   • Projects: {emp['projects_completed']}")
                        print(f"   • WFH Days: {emp['work_from_home_days']}")
                        print(f"   • Attendance: {emp['attendance_rate']}%")
                        print(f"   • Risk Level: {risk_analysis['risk_level']} ({risk_analysis['risk_probability']:.1%})")
                        if risk_analysis['risk_factors']:
                            print(f"   • Risk Factors: {', '.join(risk_analysis['risk_factors'])}")
                    else:
                        print(f"Error: {result['message']}")
                except (ValueError, IndexError):
                    print("Invalid format. Use 'find [ID]' e.g., 'find 103'")
                continue
                
            elif user_input.lower() == 'all-employees':
                print("\nComplete Employee List")
                result = self.call_function("get_all_employees")
                if result["status"] == "success":
                    employees = result["employees"]
                    summary = result["summary"]
                    
                    print(f"\nTotal Employees: {result['total_count']}")
                    print(f"ID Range: {summary['id_range']['min']} - {summary['id_range']['max']}")
                    print(f"Departments: {', '.join(summary['departments'])}")
                    
                    print(f"\nEmployee Details (RISK ANALYSIS ALGORITHM):")
                    for emp in employees:
                        risk_icon = "🚨" if emp['risk_level'] in ["HIGH", "VERY HIGH"] else "✅"
                        print(f"   {risk_icon} ID {emp['employee_id']}: {emp['department']} - ${emp['salary']:,} - {emp['years_of_experience']}yrs - Performance: {emp['performance_score']}/100 - Risk: {emp['risk_level']} ({emp['risk_probability']:.1%})")
                else:
                    print(f"Error: {result['message']}")
                continue
                
            elif user_input.lower() == 'all-ids':
                print("\nAll Employee IDs")
                result = self.call_function("get_employee_ids_only")
                if result["status"] == "success":
                    ids = result["employee_ids"]
                    print(f"\nTotal: {result['total_count']} employees")
                    print(f"Range: {result['id_range']}")
                    print(f"\nEmployee IDs:")
                    
                    # Print IDs in rows of 10 for better readability
                    for i in range(0, len(ids), 10):
                        row_ids = ids[i:i+10]
                        print(f"   {', '.join(map(str, row_ids))}")
                else:
                    print(f"Error: {result['message']}")
                continue
                
            elif user_input.lower() == 'database':
                print("\nCOMPLETE DATABASE TABLE")
                result = self.call_function("get_full_database_table")
                if result["status"] == "success":
                    data = result["database_table"]
                    columns = result["columns"]
                    
                    print(f"\nTotal Records: {result['total_records']}")
                    print(f"Columns: {len(columns)}")
                    
                    # Print header
                    print("\n" + "="*110)
                    header = f"{'ID':>3} | {'Dept':>8} | {'Salary':>7} | {'Exp':>3} | {'Perf':>4} | {'Proj':>4} | {'WFH':>3} | {'Attend':>6} | {'Risk':>4}"
                    print(header)
                    print("="*110)
                    
                    # Print data rows
                    for emp in data:
                        row = (f"{emp['employee_id']:>3} | "
                               f"{emp['department']:>8} | "
                               f"${emp['salary']:>6,} | "
                               f"{emp['years_of_experience']:>3} | "
                               f"{emp['performance_score']:>4} | "
                               f"{emp['projects_completed']:>4} | "
                               f"{emp['work_from_home_days']:>3} | "
                               f"{emp['attendance_rate']:>6.1f}% | "
                               f"{'HIGH' if emp['resignation_risk'] == 1 else 'LOW':>4}")
                        print(row)
                    print("="*110)
                    
                    print("\nLegend:")
                    print("   Exp = Years of Experience, Perf = Performance Score")
                    print("   Proj = Projects Completed, WFH = Work From Home Days")
                    print("   Attend = Attendance Rate, Risk = Resignation Risk (HIGH/LOW)")
                else:
                    print(f"Error: {result['message']}")
                continue
            
            # Regular conversation
            response = self.process_message(user_input)
            print(f"\n🤖 Assistant: {response}")

#++++++++++++++++[MAIN FUNCTION - ĐIỂM BẮT ĐẦU CHƯƠNG TRÌNH]++++++++++++++++++++++++++++++++++++
def main():
    """Main function"""
    #++++++++++++++++[THIẾT LẬP API KEY VÀ ĐƯỜNG DẪN DATABASE]++++++++++++++++++++++++++++++++++++
    API_KEY = "AIzaSyAsGegIZPJBZ__LudRDndV0dFHVCSw64rQ"
    DATABASE_PATH = r"database.csv"  # Relative path
    
    #++++++++++++++++[TẠO VÀ KHỞI TẠO CHATBOT]++++++++++++++++++++++++++++++++++++
    # Create chatbot
    chatbot = AIManagementChatbot(API_KEY, DATABASE_PATH)
    
    # Initialize
    chatbot.initialize()
    
    #++++++++++++++++[BẮT ĐẦU CHẾ ĐỘ CHAT TƯƠNG TÁC]++++++++++++++++++++++++++++++++++++
    # Start interactive chat
    chatbot.chat_interactive()

if __name__ == "__main__":
    main()