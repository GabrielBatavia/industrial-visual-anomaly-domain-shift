// @vitest-environment jsdom
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, cleanup } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { Reanalysis } from './Reanalysis';

vi.mock('./Plot',()=>({default:()=> <div role="img" aria-label="Test chart"/>}));
const {resource}=vi.hoisted(()=>({resource:vi.fn()}));
vi.mock('./common',async()=>({...await vi.importActual('./common'),useResource:resource}));
const tau=2;
const curves=['reference_1.00','brightness_0.60'].flatMap(c=>[1,2,3].map(threshold=>({condition_id:c,threshold,fpr:c==='reference_1.00'?.1:.4,fnr:0,balanced_accuracy:.8,auroc:.99,fp:1,tn:9,fn:0,tp:10})));
const data={version:'software-fixture',threshold:tau,calibration:{quantile_from_csv:2,bootstrap_ci95:[1,3]},threshold_curves:curves,validation_scores:[{image_id:'fixture',anomaly_score:2}],conditions:['reference_1.00','brightness_0.60'],uncertainty:[],graphs:[],scenarios:[],claims:[{claim:'Fixture claim',status:'INCONCLUSIVE',wording:'Test fixture',result:'Fixture',assumptions:'Fixture',limitation:'Fixture',evidence:'Fixture'}],readiness:'Software fixture only'};
describe('Final reanalysis viewer',()=>{
  beforeEach(()=>{cleanup();resource.mockImplementation((path)=>({data:path.endsWith('/summary')?data:{threshold:tau,rows:[{condition_id:'brightness_0.60',image_id:'fixture-normal',label:0,original_score:1,shifted_score:3,score_difference:2,original_pred:0,shifted_pred:1,transition:'new_false_positive'}]},error:''}));});
  it('keeps the original threshold distinct from hypothetical changes',()=>{
    render(<MemoryRouter><Reanalysis/></MemoryRouter>);
    const slider=screen.getByRole('slider');expect(slider.getAttribute('value')).toBe('1');
    fireEvent.change(slider,{target:{value:'2'}});expect(slider.getAttribute('value')).toBe('2');
    expect(screen.getByText(/No setting is saved/)).toBeTruthy();
    fireEvent.click(screen.getByRole('button',{name:'Return to original tau'}));expect(slider.getAttribute('value')).toBe('1');
  });
  it('provides an honest empty state and resets pair filters',()=>{
    render(<MemoryRouter><Reanalysis/></MemoryRouter>);
    fireEvent.change(screen.getByRole('combobox',{name:'Reanalysis ground truth'}),{target:{value:'1'}});
    expect(screen.getByText(/0 of 870 matched/)).toBeTruthy();
    fireEvent.click(screen.getByRole('button',{name:'Reset paired filters'}));
    expect(screen.getByText('fixture-normal')).toBeTruthy();
  });
  it('handles missing evidence visibly',()=>{
    resource.mockReturnValue({data:null,error:'Source changed'});
    render(<MemoryRouter><Reanalysis/></MemoryRouter>);
    expect(screen.getByRole('alert').textContent).toContain('Source changed');
  });
});
