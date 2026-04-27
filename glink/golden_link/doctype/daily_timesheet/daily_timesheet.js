// Copyright (c) 2017, watermelonUAE and contributors
// For license information, please see license.txt
cur_frm.add_fetch("employee", "employee_name", "employee_name");

frappe.ui.form.on('Daily Timesheet', {
	refresh: function(frm) {

	},
	validate: function(frm) {
        
       $.each(frm.doc.time_sheets,  function(i,  d) {
            // calculate incentive
            if (d.from_time) {
                d.timein = frm.doc.date + " " + d.from_time;
            }	
            
            if (d.to_time) {
                d.timeout = frm.doc.date + " " + d.to_time;
                d.break_hr = "01:00:00";
                d.hours = getTimeDiff(d.timeout, d.timein);
                d.fhrs = flt(timeStringToFloat(d.hours));
                
                
                var endStart = new Date("2001-01-01 10:00:00");
                var oldTime = d.hours;
                
                var oldNor = "00:00:00";
                
                var xtt= d.hours;
                var brk = d.break_hr;
                
                var tt = xtt.split(":");
                var bh = brk.split(":");
                
                for (var idx in frm.doc.time_sheets){
                
                    
                    if (frm.doc.time_sheets[idx].employee == d.employee && frm.doc.time_sheets[idx].idx < d.idx) {
                            
                            oldTime = addTimes(frm.doc.time_sheets[idx].nor_hrs, d.hours)
                            oldNor = addTimes(oldNor, frm.doc.time_sheets[idx].nor_hrs)
                    }
                
                }
                
                var timeStart = new Date("2001-01-01 " + oldTime);
                
                
                
                var time = (tt[0]*3600)+(tt[1]*60)+(tt[2]*1000) + (bh[0]*3600)+(bh[1]*60)+(bh[2]*1000)
                
                //var time = (tt[0]*3600)+(tt[1]*60)+(tt[2]*1000)
                
                var HH = time/3600;
                //console.log(time/3600);
                
                var m = moment(d.timein);
                m.add(HH, "hours");
                
                //frappe.model.set_value(doctype, name, "timeout", m.format("YYYY-MM-DD HH:mm:ss"));
                
                
                
                if (endStart < timeStart) {
                    
                    if(frm.doc.holiday == 1 ){
                        d.hot = d.hours;
                        d.fhot = flt(timeStringToFloat(d.hours));
                        d.nor_hrs = "00:00:00";
                        d.overtime = "00:00:00";
                    }
                    else{
                        
                        var x = new Date("2001-01-01 9:00:00");
                        var y = new Date("2001-01-01 " + oldNor);
                        var bal = getTimeDiff(x,y);
                        
                        var balance = new Date("2001-01-01 " + bal);
                        if(balance <= x)
                            d.nor_hrs= bal;
                        else
                            d.nor_hrs = "09:00:00";
                        
                        var bal2 = getTimeDiff(timeStart,endStart);
                        
                        var tt4 = bal2.split(":");
                        
                        var brekBl= "0"+tt4[0]+":" + tt4[1] + "0:" + tt4[2] + "0"
                        
                        //console.log("0"+tt4[0]+":" + tt4[1] + "0:" + tt4[2] + "0" + " - JJ");
                       // console.log(getTimeDiff(Date("2001-01-01 " + brk, Date("2001-01-01 " + brekBl))));
                        d.overtime = getTimeDiff(timeStart, endStart);
                        d.fot = flt(timeStringToFloat(d.overtime));
                    }
                }
                else
                {
                    if(frm.doc.holiday == 1 ){
                        d.hot = d.hours;
                        d.fhot = flt(timeStringToFloat(d.hours));
                        d.nor_hrs = "00:00:00";
                        d.overtime = "00:00:00";
                    }    
                    else{
                        d.overtime = "00:00:00";
                        d.hot = "00:00:00";
                        d.nor_hrs =  d.hours;
                        
                    }
                    
                }
        
        
        
        
            }
            if (!d.to_time) {
                 d.attendance = "Absent"
            }
            else
                d.attendance = "Present"
            
            
            
        });
        
        
		
	},
	on_submit: function(frm) {
			/*for (var idx in frm.doc.time_sheets){
				
				//if(timeStringToFloat(cur_frm.doc.time_sheets[idx].hours) > 0 )
				//{	
                    frappe.call({
						method: "glink.golden_link.doctype.daily_timesheet.daily_timesheet.create_timesheets",
						async: false,
						args: {
							employee:cur_frm.doc.time_sheets[idx].employee, 
							from_time:cur_frm.doc.time_sheets[idx].timein, 
							to_time:cur_frm.doc.time_sheets[idx].timeout, 
							hours:flt(timeStringToFloat(cur_frm.doc.time_sheets[idx].hours)),
                            over_time:flt(timeStringToFloat(cur_frm.doc.time_sheets[idx].overtime)),
                            holiday_over_time:flt(timeStringToFloat(cur_frm.doc.time_sheets[idx].hot)),
							project:cur_frm.doc.time_sheets[idx].project, 
							costing_rate: cur_frm.doc.time_sheets[idx].costing_rate,
							
						}, 
						callback: function (data) { 
							console.log(data.message); 
						} 
					});
				//}
				
			}*/
	},
	date:function(frm) {
		var pday = new Date(cur_frm.doc.date).getDay();
	
		if (pday == 5){
			
			cur_frm.set_value("holiday",1);
			}
		else{
			cur_frm.set_value("holiday",0);
		}
	},
});

		
frappe.ui.form.on("Daily Timesheet Detail", "employee", function (frm, doctype, name) {
	var d = locals[doctype][name];
    //alert("employee")
	if (cur_frm.doc.date) {
		
		frappe.model.set_value(doctype, name, "timein", cur_frm.doc.date + " 00:00:00");
		frappe.model.set_value(doctype, name, "timeout", cur_frm.doc.date + " 23:00:00");
		frappe.model.set_value(doctype, name, "project", cur_frm.doc.project);
	}
});



frappe.ui.form.on("Daily Timesheet Detail", "from_time", function (frm, doctype, name) {
     
	var d = locals[doctype][name];
    
	if (d.from_time) {
		frappe.model.set_value(doctype, name, "timein", cur_frm.doc.date + " " + d.from_time);
	}
});
frappe.ui.form.on("Daily Timesheet Detail", "to_time", function (frm, doctype, name) {
	var d = locals[doctype][name];
	if (d.to_time) {
		frappe.model.set_value(doctype, name, "timeout", cur_frm.doc.date + " " + d.to_time);
	}
});





frappe.ui.form.on("Daily Timesheet Detail", "timeout", function (frm, doctype, name) {
	
	var d = locals[doctype][name];
	
	
	if(getTimeDiff(d.timeout, d.timein)!= "NaN:NaN:NaN"){
		//console.log(getTimeDiff(d.timeout, d.timein))
		frappe.model.set_value(doctype, name, "break_hr", "01:00:00");
		frappe.model.set_value(doctype, name, "hours", getTimeDiff(d.timeout, d.timein));
        frappe.model.set_value(doctype, name, "fhrs", flt(timeStringToFloat(d.hours)));
	}
});
frappe.ui.form.on("Daily Timesheet", "refresh", function(frm) {
	
    /*frm.add_custom_button(__("Create Timesheet"), function() {
        // When this button is clicked, do this
			
			for (var idx in cur_frm.doc.time_sheets){
				console.log(cur_frm.doc.time_sheets[idx].project)
				
				if(timeStringToFloat(cur_frm.doc.time_sheets[idx].hours) > 0 )
				{	frappe.call({
						method: "glink.golden_link.doctype.daily_timesheet.daily_timesheet.create_timesheets",
						async: false,
						args: {
							employee:cur_frm.doc.time_sheets[idx].employee, 
							from_time:cur_frm.doc.time_sheets[idx].timein, 
							to_time:cur_frm.doc.time_sheets[idx].timeout, 
							hours:flt(timeStringToFloat(cur_frm.doc.time_sheets[idx].hours)), 
							project:cur_frm.doc.time_sheets[idx].project, 
						}, 
						callback: function (data) { 
							console.log(data.message); 
						} 
					});
				}
			}
    });*/
});

frappe.ui.form.on("Daily Timesheet Detail", "hours", function (frm, doctype, name) {
	var d = locals[doctype][name];
		
		
		var endStart = new Date("2001-01-01 10:00:00");
		var oldTime = d.hours;
		
		var oldNor = "00:00:00";
		
		var xtt= d.hours;
		var brk = d.break_hr;
		
		var tt = xtt.split(":");
		var bh = brk.split(":");
		
		for (var idx in frm.doc.time_sheets){
		
			
			if (frm.doc.time_sheets[idx].employee == d.employee && frm.doc.time_sheets[idx].idx < d.idx) {
					
				    oldTime = addTimes(frm.doc.time_sheets[idx].nor_hrs, d.hours)
				    oldNor = addTimes(oldNor, frm.doc.time_sheets[idx].nor_hrs)
			}
		
		}
		
		var timeStart = new Date("2001-01-01 " + oldTime);
		
		
		
		var time = (tt[0]*3600)+(tt[1]*60)+(tt[2]*1000) + (bh[0]*3600)+(bh[1]*60)+(bh[2]*1000)
		
		//var time = (tt[0]*3600)+(tt[1]*60)+(tt[2]*1000)
		
		var HH = time/3600;
		//console.log(time/3600);
		
		var m = moment(d.timein);
		m.add(HH, "hours");
		
		//frappe.model.set_value(doctype, name, "timeout", m.format("YYYY-MM-DD HH:mm:ss"));
		
		
		
		if (endStart < timeStart) {
			
			if(cur_frm.doc.holiday == 1 ){
				frappe.model.set_value(doctype, name, "hot", d.hours);
				frappe.model.set_value(doctype, name, "nor_hrs", "00:00:00");
				frappe.model.set_value(doctype, name, "overtime", "00:00:00");
			}
			else{
				
				var x = new Date("2001-01-01 9:00:00");
				var y = new Date("2001-01-01 " + oldNor);
				var bal = getTimeDiff(x,y);
				
				var balance = new Date("2001-01-01 " + bal);
				if(balance <= x)
					frappe.model.set_value(doctype, name, "nor_hrs", bal);
				else
					frappe.model.set_value(doctype, name, "nor_hrs", "09:00:00");
				
				var bal2 = getTimeDiff(timeStart,endStart);
				
				var tt4 = bal2.split(":");
				
				var brekBl= "0"+tt4[0]+":" + tt4[1] + "0:" + tt4[2] + "0"
				
				//console.log("0"+tt4[0]+":" + tt4[1] + "0:" + tt4[2] + "0" + " - JJ");
				//console.log(getTimeDiff(Date("2001-01-01 " + brk, Date("2001-01-01 " + brekBl))));
                var ot = getTimeDiff(timeStart, endStart);
				frappe.model.set_value(doctype, name, "overtime", ot);
                frappe.model.set_value(doctype, name, "fot", flt(timeStringToFloat(ot)));
				
			}
		}
		else
		{
				
			
			frappe.model.set_value(doctype, name, "overtime", "00:00:00");
			frappe.model.set_value(doctype, name, "hot", "00:00:00");
			frappe.model.set_value(doctype, name, "nor_hrs", d.hours);
			
		}
		
	
});


function timeStringToFloat(time) {
  var hoursMinutes = time.split(/[.:]/);
  var hours = parseInt(hoursMinutes[0], 10);
  var minutes = hoursMinutes[1] ? parseInt(hoursMinutes[1], 10) : 0;
  return hours + minutes / 60;
}

function getTimeDiff(tEnd, tStart){
	var timeStart = new Date(tStart).getTime();
	var timeEnd = new Date(tEnd).getTime();
	var hourDiff = timeEnd - timeStart; //in ms
	var secDiff = hourDiff / 1000; //in s
	var minDiff = hourDiff / 60 / 1000; //in minutes
	var hDiff = hourDiff / 3600 / 1000; //in hours
	
	var hh = Math.floor(hDiff);
	var mm = Math.floor(minDiff) - 60 * hh;
	var sec = Math.floor(secDiff) - (3600 * hh) - (60 * mm);

	return  hh + ":" + mm + ":" + sec
}

function getTotal(frm, employee, row){
		var tot = new Date();
		for (var idx in frm.doc.time_sheets){
			if( frm.doc.time_sheets[idx].employee ==  employee && row < idx){
					console.log(frm.doc.time_sheets[idx].employee + ":" + frm.doc.time_sheets[idx].hours)
					
			}
		}
		return 0;
}
function addTimes (startTime, endTime) {
	  var times = [ 0, 0, 0 ]
	  var max = times.length

	  var a = (startTime || '').split(':')
	  var b = (endTime || '').split(':')

	  // normalize time values
	  for (var i = 0; i < max; i++) {
		a[i] = isNaN(parseInt(a[i])) ? 0 : parseInt(a[i])
		b[i] = isNaN(parseInt(b[i])) ? 0 : parseInt(b[i])
	  }

	  // store time values
	  for (var i = 0; i < max; i++) {
		times[i] = a[i] + b[i]
	  }

	  var hours = times[0]
	  var minutes = times[1]
	  var seconds = times[2]

	  if (seconds > 60) {
		var m = (seconds / 60) << 0
		minutes += m
		seconds -= 60 * m
	  }

	  if (minutes > 60) {
		var h = (minutes / 60) << 0
		hours += h
		minutes -= 60 * h
	  }

	  return ('0' + hours).slice(-2) + ':' + ('0' + minutes).slice(-2) + ':' + ('0' + seconds).slice(-2)
}