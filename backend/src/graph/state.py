import operator
from typing import Annotated, Any, Dict, List, Optional, TypedDict

#Error report
class ComplianceIssue(TypedDict):
    category: str
    description: str #specifies the issue
    severity: str #CRITICAL, WARNING
    timestamp: Optional[str]

class VideoAuditState(TypedDict):
    '''
    main container holds all the information about the audit
    right from the initial url to the final rre
    '''
    #input
    video_url: str
    video_id: str

    #ingest and extraction data 
    local_file_path: Optional[str]
    video_metadata: Optional[Dict[str, Any]] # e.g., duration, resolution, codec, etc.
    transcript: Optional[str]
    ocr_text: List[str]    

    #analysis results- list of all violations
    compliance_results: Annotated[List[ComplianceIssue], operator.add]

    #final
    final_status: str #pass/fail
    final_report: str

    #system observability
    errors: Annotated[List[str], operator.add] #api timeout, system level errors, etc.
