#!/usr/bin/env python3
"""Test script for SafeOmniAMP with multiple peptide sequences"""

import sys
import os
sys.path.insert(0, '/home/labpc17c/safeomniamp/backend')

from app import app, analyze_sequence, calculate_safety

def format_tool_result(tool_name, analysis_result):
    """Format tool result for display"""
    if tool_name == 'AMPlify':
        pred = 'AMP' if analysis_result.get('safe', False) else 'Non-AMP'
        return 'PASS' if analysis_result.get('safe', False) else 'FAIL'
    elif tool_name == 'MACREL-AMP':
        return 'PASS' if analysis_result.get('safe', False) else 'FAIL'
    elif tool_name == 'HemoPI2':
        return 'PASS' if analysis_result.get('safe', False) else 'FAIL'
    elif tool_name == 'MACREL-NH':
        non_hemo = analysis_result.get('non_hemo_probability', 0)
        return 'PASS' if non_hemo >= 0.5 else 'FAIL'
    elif tool_name == 'ToxiPep':
        return 'PASS' if analysis_result.get('safe', False) else 'FAIL'
    elif tool_name == 'ToxinPred3':
        return 'PASS' if analysis_result.get('safe', False) else 'FAIL'
    return 'N/A'

def run_test(sequence_id, sequence):
    """Run full analysis on a sequence and return results"""
    output_dir = '/tmp/safeomniamp_test'
    os.makedirs(output_dir, exist_ok=True)
    
    analysis = analyze_sequence(sequence, output_dir)
    safety = calculate_safety(analysis)
    
    return {
        'sequence_id': sequence_id,
        'sequence': sequence,
        'analysis': analysis,
        'safety': safety
    }

def main():
    """Run all tests and generate report"""
    
    test_sequences = [
        ("AAAA", "Simple sequence"),
        ("ASDWED", "Borderline ToxiPep"),
        ("AMSWAWDAWAWS", "Example from task"),
        ("KRRRRRRRRRRR", "High positive charge"),
        ("WWLLLLLLLLLLLL", "Hydrophobic"),
        ("GLFGETKTWDFAK", "Example from HemoPI2")
    ]
    
    tool_order = ['AMPlify', 'MACREL-AMP', 'HemoPI2', 'MACREL-NH', 'ToxiPep', 'ToxinPred3']
    
    results = []
    errors = []
    total_tests = 0
    passed_tests = 0
    
    for seq_id, description in test_sequences:
        try:
            result = run_test(seq_id, seq_id)
            analysis = result['analysis']
            safety = result['safety']
            
            row = {
                'Sequence': seq_id,
                'AMPlify': format_tool_result('AMPlify', analysis.get('AMPlify', {})),
                'MACREL-AMP': format_tool_result('MACREL-AMP', analysis.get('MACREL', {})),
                'HemoPI2': format_tool_result('HemoPI2', analysis.get('HemoPI2', {})),
                'MACREL-NH': format_tool_result('MACREL-NH', analysis.get('MACREL', {})),
                'ToxiPep': format_tool_result('ToxiPep', analysis.get('ToxiPep', {})),
                'ToxinPred3': format_tool_result('ToxinPred3', analysis.get('ToxinPred3', {})),
                'Criteria': f"{safety['passed_criteria']}/{safety['total_criteria']}",
                'Safety': safety['safety']
            }
            results.append(row)
            
            total_tests += 8
            if row['AMPlify'] == 'PASS':
                passed_tests += 1
            if row['MACREL-AMP'] == 'PASS':
                passed_tests += 1
            if row['HemoPI2'] == 'PASS':
                passed_tests += 1
            if row['MACREL-NH'] == 'PASS':
                passed_tests += 1
            if row['ToxiPep'] == 'PASS':
                passed_tests += 1
            if row['ToxinPred3'] == 'PASS':
                passed_tests += 1
            if safety['safety'] in ['SAFE', 'CONDITIONALLY SAFE']:
                passed_tests += 1
            if safety['passed_criteria'] == safety['total_criteria']:
                passed_tests += 1
                
        except Exception as e:
            errors.append(f"{seq_id}: {str(e)}")
    
    print("=" * 120)
    print("SAFEOMNIIAMP TEST RESULTS")
    print("=" * 120)
    print()
    
    header = ["Sequence", "AMPlify", "MACREL-AMP", "HemoPI2", "MACREL-NH", "ToxiPep", "ToxinPred3", "Criteria", "Safety"]
    print(f"{header[0]:<15} {header[1]:<10} {header[2]:<12} {header[3]:<10} {header[4]:<12} {header[5]:<10} {header[6]:<15} {header[7]:<10} {header[8]:<20}")
    print("-" * 120)
    for row in results:
        print(f"{row['Sequence']:<15} {row['AMPlify']:<10} {row['MACREL-AMP']:<12} {row['HemoPI2']:<10} {row['MACREL-NH']:<12} {row['ToxiPep']:<10} {row['ToxinPred3']:<15} {row['Criteria']:<10} {row['Safety']:<20}")
    
    print()
    print("=" * 120)
    print("SUMMARY")
    print("=" * 120)
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success rate: {(passed_tests/total_tests*100):.1f}%")
    print()
    
    if errors:
        print("ERRORS:")
        for err in errors:
            print(f"  - {err}")
    
    print()
    print("=" * 120)
    print("FILES MODIFIED")
    print("=" * 120)
    print("  /home/labpc17c/safeomniamp/backend/app.py")
    print()
    print("=" * 120)
    print("SYNTAX VERIFICATION")
    print("=" * 120)
    
    import py_compile
    try:
        py_compile.compile('/home/labpc17c/safeomniamp/backend/app.py', doraise=True)
        print("  SYNAX OK")
    except py_compile.PyCompileError as e:
        print(f"  SYNTAX ERROR: {e}")
    
    return 0 if not errors else 1

if __name__ == '__main__':
    sys.exit(main())
