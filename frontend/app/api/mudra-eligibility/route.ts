import { NextResponse } from 'next/server';

export const revalidate = 0;

export async function POST(req: Request) {
  try {
    const body = await req.json().catch(() => ({}));
    const age = Number(body.age ?? 25);
    const hasBusiness = body.has_business !== false && body.has_business !== 'no';
    const businessType = body.business_type || 'Micro Enterprise';
    const loanAmount = Number(body.needs_loan_amount ?? 50000);

    let status = 'Eligible';
    let category = 'Shishu';
    let maxLimit = 50000;
    let reason = 'Applicant qualifies for Mudra loan under the Shishu category up to Rs 50,000.';
    let docs = [
      'Aadhaar Card / Voter ID (Proof of Identity)',
      'PAN Card (or Form 60)',
      'Proof of Residence (Utility Bill)',
      '2 Recent Passport Photographs',
      'Quotation / Invoice for Machinery or Stock',
    ];

    if (age < 18) {
      status = 'Ineligible';
      category = 'Ineligible (Underage)';
      reason = 'Applicant must be at least 18 years of age.';
      docs = [];
    } else if (!hasBusiness) {
      status = 'Ineligible';
      category = 'Ineligible (No Business)';
      reason = 'Mudra loans are strictly for micro/small non-farm income-generating enterprises.';
      docs = [];
    } else if (loanAmount > 1000000) {
      status = 'Ineligible';
      category = 'Not Covered under Mudra';
      reason = 'Loan amount exceeds maximum Mudra limit of Rs 10 Lakhs. Commercial MSME loan recommended.';
      docs = ['Project Report', 'Property Collateral Documents', '3 Years ITR & Balance Sheet'];
    } else if (loanAmount > 500000) {
      category = 'Tarun';
      maxLimit = 1000000;
      reason = 'Applicant qualifies under Tarun category up to Rs 10 Lakhs.';
      docs = [
        'Aadhaar Card & PAN Card',
        'Business Address & GST / Udyam Registration',
        'Audited Balance Sheet & P&L for 2 Years',
        'Income Tax Returns (ITR) for 2 Years',
        '12 Months Bank Account Statement',
        'Detailed Business Project Report',
      ];
    } else if (loanAmount > 50000) {
      category = 'Kishor';
      maxLimit = 500000;
      reason = 'Applicant qualifies under Kishor category up to Rs 5 Lakhs.';
      docs = [
        'Aadhaar Card & PAN Card',
        'Proof of Business Registration (GST / Shop License / Udyam)',
        'Bank Account Statement for last 6 months',
        'Estimated Balance Sheet for expansion',
        'Machinery / Inventory Purchase Quotation',
      ];
    }

    return NextResponse.json({
      scheme: 'Pradhan Mantri Mudra Yojana (PMMY)',
      scheme_hindi: 'प्रधानमंत्री मुद्रा योजना',
      category,
      eligibility_status: status,
      max_loan_limit: maxLimit,
      requested_amount: loanAmount,
      business_type: businessType,
      reason,
      document_checklist: docs,
      data_source: 'Local Mudra Rule Engine v1.0',
      checked_at: new Date().toISOString(),
    });
  } catch (error) {
    return NextResponse.json(
      { error: 'Failed to evaluate Mudra eligibility' },
      { status: 500 }
    );
  }
}
