/*
   Licensed to the Apache Software Foundation (ASF) under one or more
   contributor license agreements.  See the NOTICE file distributed with
   this work for additional information regarding copyright ownership.
   The ASF licenses this file to You under the Apache License, Version 2.0
   (the "License"); you may not use this file except in compliance with
   the License.  You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
*/
var showControllersOnly = false;
var seriesFilter = "";
var filtersOnlySampleSeries = true;

/*
 * Add header in statistics table to group metrics by category
 * format
 *
 */
function summaryTableHeader(header) {
    var newRow = header.insertRow(-1);
    newRow.className = "tablesorter-no-sort";
    var cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Requests";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 3;
    cell.innerHTML = "Executions";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 7;
    cell.innerHTML = "Response Times (ms)";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 1;
    cell.innerHTML = "Throughput";
    newRow.appendChild(cell);

    cell = document.createElement('th');
    cell.setAttribute("data-sorter", false);
    cell.colSpan = 2;
    cell.innerHTML = "Network (KB/sec)";
    newRow.appendChild(cell);
}

/*
 * Populates the table identified by id parameter with the specified data and
 * format
 *
 */
function createTable(table, info, formatter, defaultSorts, seriesIndex, headerCreator) {
    var tableRef = table[0];

    // Create header and populate it with data.titles array
    var header = tableRef.createTHead();

    // Call callback is available
    if(headerCreator) {
        headerCreator(header);
    }

    var newRow = header.insertRow(-1);
    for (var index = 0; index < info.titles.length; index++) {
        var cell = document.createElement('th');
        cell.innerHTML = info.titles[index];
        newRow.appendChild(cell);
    }

    var tBody;

    // Create overall body if defined
    if(info.overall){
        tBody = document.createElement('tbody');
        tBody.className = "tablesorter-no-sort";
        tableRef.appendChild(tBody);
        var newRow = tBody.insertRow(-1);
        var data = info.overall.data;
        for(var index=0;index < data.length; index++){
            var cell = newRow.insertCell(-1);
            cell.innerHTML = formatter ? formatter(index, data[index]): data[index];
        }
    }

    // Create regular body
    tBody = document.createElement('tbody');
    tableRef.appendChild(tBody);

    var regexp;
    if(seriesFilter) {
        regexp = new RegExp(seriesFilter, 'i');
    }
    // Populate body with data.items array
    for(var index=0; index < info.items.length; index++){
        var item = info.items[index];
        if((!regexp || filtersOnlySampleSeries && !info.supportsControllersDiscrimination || regexp.test(item.data[seriesIndex]))
                &&
                (!showControllersOnly || !info.supportsControllersDiscrimination || item.isController)){
            if(item.data.length > 0) {
                var newRow = tBody.insertRow(-1);
                for(var col=0; col < item.data.length; col++){
                    var cell = newRow.insertCell(-1);
                    cell.innerHTML = formatter ? formatter(col, item.data[col]) : item.data[col];
                }
            }
        }
    }

    // Add support of columns sort
    table.tablesorter({sortList : defaultSorts});
}

$(document).ready(function() {

    // Customize table sorter default options
    $.extend( $.tablesorter.defaults, {
        theme: 'blue',
        cssInfoBlock: "tablesorter-no-sort",
        widthFixed: true,
        widgets: ['zebra']
    });

    var data = {"OkPercent": 100.0, "KoPercent": 0.0};
    var dataset = [
        {
            "label" : "FAIL",
            "data" : data.KoPercent,
            "color" : "#FF6347"
        },
        {
            "label" : "PASS",
            "data" : data.OkPercent,
            "color" : "#9ACD32"
        }];
    $.plot($("#flot-requests-summary"), dataset, {
        series : {
            pie : {
                show : true,
                radius : 1,
                label : {
                    show : true,
                    radius : 3 / 4,
                    formatter : function(label, series) {
                        return '<div style="font-size:8pt;text-align:center;padding:2px;color:white;">'
                            + label
                            + '<br/>'
                            + Math.round10(series.percent, -2)
                            + '%</div>';
                    },
                    background : {
                        opacity : 0.5,
                        color : '#000'
                    }
                }
            }
        },
        legend : {
            show : true
        }
    });

    // Creates APDEX table
    createTable($("#apdexTable"), {"supportsControllersDiscrimination": true, "overall": {"data": [0.981271676300578, 500, 1500, "Total"], "isController": false}, "titles": ["Apdex", "T (Toleration threshold)", "F (Frustration threshold)", "Label"], "items": [{"data": [1.0, 500, 1500, "RP-05 Reporte de morosidad"], "isController": false}, {"data": [1.0, 500, 1500, "00 Inicio de sesión-0"], "isController": false}, {"data": [1.0, 500, 1500, "RP-02 Búsqueda del cliente en el cobro"], "isController": false}, {"data": [1.0, 500, 1500, "00 Inicio de sesión-1"], "isController": false}, {"data": [1.0, 500, 1500, "RP-01 Búsqueda de clientes por CUIL"], "isController": false}, {"data": [1.0, 500, 1500, "RP-01 Búsqueda de clientes por documento"], "isController": false}, {"data": [1.0, 500, 1500, "RP-05 Comprobantes del día"], "isController": false}, {"data": [1.0, 500, 1500, "RP-05 Listado de solicitudes"], "isController": false}, {"data": [0.9979035639412998, 500, 1500, "RP-03 Deuda del cliente"], "isController": false}, {"data": [1.0, 500, 1500, "RP-03 Registro del cobro"], "isController": false}, {"data": [1.0, 500, 1500, "RP-03 Registro del cobro-1"], "isController": false}, {"data": [0.0, 500, 1500, "RP-05 Tablero gerencial"], "isController": false}, {"data": [0.49038461538461536, 500, 1500, "RP-05 Reporte de cartera"], "isController": false}, {"data": [1.0, 500, 1500, "RP-03 Registro del cobro-0"], "isController": false}, {"data": [1.0, 500, 1500, "00 Apertura de la caja"], "isController": false}, {"data": [0.85, 500, 1500, "00 Inicio de sesión (formulario)"], "isController": false}, {"data": [1.0, 500, 1500, "RP-01 Búsqueda de clientes por apellido"], "isController": false}, {"data": [1.0, 500, 1500, "00 Apertura de la caja-0"], "isController": false}, {"data": [1.0, 500, 1500, "00 Inicio de sesión"], "isController": false}, {"data": [1.0, 500, 1500, "00 Apertura de la caja-1"], "isController": false}]}, function(index, item){
        switch(index){
            case 0:
                item = item.toFixed(3);
                break;
            case 1:
            case 2:
                item = formatDuration(item);
                break;
        }
        return item;
    }, [[0, 0]], 3);

    // Create statistics table
    createTable($("#statisticsTable"), {"supportsControllersDiscrimination": true, "overall": {"data": ["Total", 4325, 0, 0.0, 79.63468208092495, 10, 2190, 39.0, 73.0, 137.69999999999982, 1688.7399999999998, 7.216030432461292, 370.69293835299317, 2.1000248572435596], "isController": false}, "titles": ["Label", "#Samples", "FAIL", "Error %", "Average", "Min", "Max", "Median", "90th pct", "95th pct", "99th pct", "Transactions/s", "Received", "Sent"], "items": [{"data": ["RP-05 Reporte de morosidad", 52, 0, 0.0, 288.0576923076923, 256, 387, 282.5, 331.0, 341.44999999999993, 387.0, 0.09012194191987466, 92.75749420273277, 0.018570048579192925], "isController": false}, {"data": ["00 Inicio de sesión-0", 10, 0, 0.0, 313.79999999999995, 188, 461, 330.0, 460.1, 461.0, 461.0, 0.20255215718047398, 0.15943070184322464, 0.08005161915130647], "isController": false}, {"data": ["RP-02 Búsqueda del cliente en el cobro", 477, 0, 0.0, 47.190775681341705, 36, 143, 42.0, 57.19999999999999, 82.0, 128.1999999999997, 0.8024359060628491, 15.97538393540559, 0.16673879775502992], "isController": false}, {"data": ["00 Inicio de sesión-1", 10, 0, 0.0, 30.6, 17, 86, 22.0, 81.9, 86.0, 86.0, 0.2039775624681285, 2.6686798827129015, 0.03625382457929628], "isController": false}, {"data": ["RP-01 Búsqueda de clientes por CUIL", 313, 0, 0.0, 17.015974440894578, 12, 82, 15.0, 18.600000000000023, 27.0, 81.86000000000001, 0.526928043177797, 6.333585907368406, 0.10703225877049001], "isController": false}, {"data": ["RP-01 Búsqueda de clientes por documento", 313, 0, 0.0, 18.012779552715653, 12, 81, 15.0, 19.600000000000023, 26.900000000000034, 80.86000000000001, 0.5269076413391871, 6.331762482913378, 0.10805723113401297], "isController": false}, {"data": ["RP-05 Comprobantes del día", 475, 0, 0.0, 16.269473684210517, 11, 81, 15.0, 18.0, 24.19999999999999, 67.6400000000001, 0.8029168702131364, 8.566877045853316, 0.17485396685305607], "isController": false}, {"data": ["RP-05 Listado de solicitudes", 312, 0, 0.0, 44.394230769230774, 35, 132, 39.0, 55.0, 81.0, 123.61000000000001, 0.5274011967950235, 73.4420528235826, 0.10867348879272457], "isController": false}, {"data": ["RP-03 Deuda del cliente", 477, 0, 0.0, 64.9706498951782, 32, 665, 51.0, 106.0, 125.09999999999997, 215.97999999999973, 0.8024224072672218, 19.238489885608544, 0.15866820169904952], "isController": false}, {"data": ["RP-03 Registro del cobro", 477, 0, 0.0, 59.34171907756818, 44, 339, 52.0, 68.19999999999999, 89.0, 258.83999999999935, 0.8024656050119613, 10.414478886806085, 0.5526775507723521], "isController": false}, {"data": ["RP-03 Registro del cobro-1", 477, 0, 0.0, 26.08805031446541, 19, 127, 23.0, 30.0, 38.0, 93.479999999999, 0.8025128578711033, 9.891720831728026, 0.1605163726502945], "isController": false}, {"data": ["RP-05 Tablero gerencial", 52, 0, 0.0, 1754.5576923076924, 1647, 2190, 1742.0, 1839.5, 1878.1, 2190.0, 0.08983220380853993, 2.264504391844618, 0.016668084691037685], "isController": false}, {"data": ["RP-05 Reporte de cartera", 52, 0, 0.0, 1353.5384615384612, 1274, 1502, 1355.0, 1408.3, 1443.6499999999999, 1502.0, 0.08995854986817611, 26.021728625437685, 0.018360680588328918], "isController": false}, {"data": ["RP-03 Registro del cobro-0", 477, 0, 0.0, 33.09853249475891, 24, 234, 28.0, 37.19999999999999, 54.2999999999999, 184.31999999999982, 0.80249530615953, 0.5233598607872529, 0.3921851446678645], "isController": false}, {"data": ["00 Apertura de la caja", 6, 0, 0.0, 30.0, 27, 37, 28.5, 37.0, 37.0, 37.0, 0.12261914493582932, 1.387129077086569, 0.06023186513937709], "isController": false}, {"data": ["00 Inicio de sesión (formulario)", 10, 0, 0.0, 266.3, 10, 925, 21.5, 913.2, 925.0, 925.0, 0.19954503731492199, 0.6978230260007184, 0.024358525062856688], "isController": false}, {"data": ["RP-01 Búsqueda de clientes por apellido", 313, 0, 0.0, 48.955271565495245, 39, 180, 44.0, 56.60000000000002, 85.0, 139.72000000000003, 0.526856200239021, 105.21115573029759, 0.10628288906142166], "isController": false}, {"data": ["00 Apertura de la caja-0", 6, 0, 0.0, 14.5, 13, 17, 14.0, 17.0, 17.0, 17.0, 0.12265423770391266, 0.0778566938550227, 0.0378503311664418], "isController": false}, {"data": ["00 Inicio de sesión", 10, 0, 0.0, 345.2, 209, 484, 357.5, 482.9, 484.0, 484.0, 0.20246603632240692, 2.8082671944281348, 0.11600275733433217], "isController": false}, {"data": ["00 Apertura de la caja-1", 6, 0, 0.0, 14.833333333333334, 13, 20, 14.0, 20.0, 20.0, 20.0, 0.1226592525962875, 1.3097229178591872, 0.0223996877299861], "isController": false}]}, function(index, item){
        switch(index){
            // Errors pct
            case 3:
                item = item.toFixed(2) + '%';
                break;
            // Mean
            case 4:
            // Mean
            case 7:
            // Median
            case 8:
            // Percentile 1
            case 9:
            // Percentile 2
            case 10:
            // Percentile 3
            case 11:
            // Throughput
            case 12:
            // Kbytes/s
            case 13:
            // Sent Kbytes/s
                item = item.toFixed(2);
                break;
        }
        return item;
    }, [[0, 0]], 0, summaryTableHeader);

    // Create error table
    createTable($("#errorsTable"), {"supportsControllersDiscrimination": false, "titles": ["Type of error", "Number of errors", "% in errors", "% in all samples"], "items": []}, function(index, item){
        switch(index){
            case 2:
            case 3:
                item = item.toFixed(2) + '%';
                break;
        }
        return item;
    }, [[1, 1]]);

        // Create top5 errors by sampler
    createTable($("#top5ErrorsBySamplerTable"), {"supportsControllersDiscrimination": false, "overall": {"data": ["Total", 4325, 0, "", "", "", "", "", "", "", "", "", ""], "isController": false}, "titles": ["Sample", "#Samples", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors", "Error", "#Errors"], "items": [{"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}, {"data": [], "isController": false}]}, function(index, item){
        return item;
    }, [[0, 0]], 0);

});
